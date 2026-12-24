"""Runs every program of lesson 18 (code/*.py) and the measuring scripts beside it on the CPU with gloo, two processes (one run with four), this computer only, and writes l18.json.
The two-card timing is speed.py and is not started here. usage: PY=<the course's python> python3 measure.py      (about 2 minutes, cards hidden)
Two processes write to one screen, so two lines can run into each other: such a pair is put on two lines again (whole()); order and text stay. Folders are removed from error texts."""
import json, os, re, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(H + '/../../..'); PY = os.path.expanduser(os.environ.get('PY', 'python'))
run = tempfile.mkdtemp(); [shutil.copy(f'{T}/training_loop/src/lesson5/code/{f}.py', run) for f in ('alice', 'loop', 'evaluate')]; shutil.copy(T + '/src/world/book.txt', run)
ENV = dict(os.environ, PYTHONPATH=f'{run}:{T}/src/model', PYTHONDONTWRITEBYTECODE='1', GLOO_SOCKET_IFNAME='lo', OMP_NUM_THREADS='2', CUDA_VISIBLE_DEVICES='')
def launch(f, *args, ranks=2, **env):
    p = subprocess.run(['timeout', '-k', '5', '90', 'nice', '-n', '15', PY, '-m', 'torch.distributed.run', '--standalone', '--nproc_per_node', str(ranks), f'{H}/{f}.py', *args], cwd=run, env=dict(ENV, **env), stdin=subprocess.DEVNULL, capture_output=True, text=True)
    return p.stdout, p.stderr, p.returncode
whole = lambda out: '\n'.join(l for l in re.sub(r'(?<=.)(?=(?:epoch \d, )?rank \d(?:,|:| of| had))(?<!, )', '\n', out).split('\n') if l.strip())
clean = lambda s: re.sub(r'\[/__w/[^\]]*/([\w.]+:\d+)\]', r'[\1]', s).rstrip()
D = {'programs': {}}
def program(n, key=None, ranks=2, **env):
    out, err, code = launch('code/' + n, ranks=ranks, **env); out = whole(out)
    e = [clean(l.split(': ', 1)[1]) for l in err.splitlines() if re.match(r'\[rank\d\]: \w*Error', l)]
    lines = [int(m) for m in re.findall(rf'\[rank0\]:   File "[^"]*{n}\.py", line (\d+)', err)]
    D['programs'][key or n] = {'out': out, 'errors': e, 'line of rank 0': lines, 'exit code': code}; print(key or n, code, flush=True)
for n in ('hello', 'allreduce', 'mean_slopes', 'sampler', 'copies', 'train_ddp', 'nosync', 'puzzle', 'find', 'fixed', 'unused', 'skip', 'compare'): program(n)
program('train_ddp', 'train_ddp, 4 ranks', ranks=4, OMP_NUM_THREADS='1')
program('puzzle', 'puzzle, TORCH_DISTRIBUTED_DEBUG=DETAIL', TORCH_DISTRIBUTED_DEBUG='DETAIL')
dump = run + '/trace_'; program('puzzle', 'puzzle, a place for the recorder file', TORCH_FR_DUMP_TEMP_FILE=dump); D['files the recorder wrote on a gloo timeout'] = len([f for f in os.listdir(run) if f.startswith('trace_')])
quick = run + '/quick.py'; open(quick, 'w').write(open(H + '/code/puzzle.py').read().split('if rank == 1:\n    time.sleep')[0].replace('seconds=5', 'minutes=30')); D['puzzle, normal limit, rank 1 does not wait'] = [clean(l.split(': ', 1)[1]) for l in launch(os.path.relpath(quick[:-3], H))[1].splitlines() if re.match(r'\[rank\d\]: \w*Error', l)]
last = lambda f, *a: json.loads(launch(f, *a)[0].strip().splitlines()[-1])
D['equal'] = last('equal'); D['facts'] = last('facts'); D['gpt'] = last('gpt_calls'); D['extra'] = last('extra'); D['mech'] = last('mech'); D['shares'] = last('shares')
D['DETAIL'] = {c: (lambda r: {'said': [clean(l) for l in r[0].splitlines()], 'segmentation fault': 'SIGSEGV' in r[1] or 'exitcode: -11' in r[1]})(launch('modes', c, TORCH_DISTRIBUTED_DEBUG='DETAIL')) for c in ('kind', 'shape', 'ddp')}
D['unused'] = {f'{u}, {f}': [clean(l) for l in launch('unused_cases', u, f)[0].splitlines() if l.startswith('rank') or l.startswith('Parameter')] for u in ('none', 'rank0') for f in ('no', 'find')}
D['rank 0 measures alone'] = {m: [clean(l) for l in launch('buffer_eval', m)[0].splitlines()] for m in ('ddp', 'model')}
D['programs']['one'] = {'out': subprocess.run([PY, H + '/code/one.py'], cwd=run, env=ENV, capture_output=True, text=True).stdout.rstrip()}
D['sampler without set_epoch'] = json.loads(subprocess.run([PY, '-c', 'import json; from torch.utils.data import DistributedSampler as S; s = [S(list(range(7)), num_replicas=2, rank=r, shuffle=True, seed=0) for r in (0, 1)]; print(json.dumps([[list(q) for q in s] for _ in range(2)]))'], cwd=run, env=ENV, capture_output=True, text=True).stdout)
D['torch'] = D['facts'][0]['torch']; json.dump(D, open(H + '/l18.json', 'w'), indent=1); shutil.rmtree(run)
