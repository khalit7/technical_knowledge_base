"""Runs every program of lesson 20 (code/*.py), facts.py and facts_more.py on the CPU with gloo, this computer only, cards hidden, and writes l20.json.
usage: PY=<the course's python> python3 measure.py      (about 3 minutes; at most 4 processes with 1 thread each)
Two processes write to one screen: lines that ran into each other are put on lines of their own, and where a program does not wait for turns ("sorted" below) rank 0's lines come first. Folders are removed from error texts."""
import json, os, re, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(H + '/../../..'); PY = os.path.expanduser(os.environ.get('PY', 'python')); run = tempfile.mkdtemp(dir=os.environ.get('SCRATCH'))
ENV = dict(os.environ, PYTHONPATH=f'{H}/code:{T}/src/model:{T}/src/dist', PYTHONDONTWRITEBYTECODE='1', GLOO_SOCKET_IFNAME='lo', OMP_NUM_THREADS='1', CUDA_VISIBLE_DEVICES='', TORCH_FR_BUFFER_SIZE='20000', DST_SCRATCH=run)
def launch(f, *a, ranks=2):
    p = subprocess.run(['timeout', '-k', '5', '150', 'nice', '-n', '15', PY, '-m', 'torch.distributed.run', '--standalone', '--nproc_per_node', str(ranks), f'{H}/{f}.py', *map(str, a)], cwd=run, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True); return p.stdout, p.stderr, p.returncode
whole = lambda out: [l.rstrip() for l in re.sub(r'(?<=.)(?=rank \d(?: holds| without| after|, step|, new))', '\n', out).split('\n') if l.strip()]
clean = lambda s: re.sub(r'\[/__w/[^\]]*/([\w.]+:\d+)\]', r'[\1]', s).split(' This is typically')[0].rstrip()
D = {'programs': {}}
def program(n, *a, ranks=2, order=False):
    out, err, code = launch('code/' + n, *a, ranks=ranks); L = whole(out); L = sorted(L, key=lambda l: re.search(r'rank (\d)', l).group(1)) if order else L; key = ' '.join(map(str, [n, *a]))
    D['programs'][key] = {'out': '\n'.join(L), 'errors': sorted({l[:8] + clean(l.split(': ', 1)[1]) for l in err.splitlines() if re.match(r'\[rank\d\]: \w*Error', l)}), 'exit code': code, 'ranks': ranks}; print(key, code, flush=True)
for how in ('rows', 'columns'): program('puzzle', how, order=True)
for n in ('make', 'ops', 'move', 'back', 'orders', 'train_tp', 'fsdp_parts'): program(n)
for how in ('simple', 'seeds'): program('meta', how)
program('both', ranks=4)
program('broken', order=True)
for k in range(4): program('mend', k, order=True)
for w in (2, 4):
    out, err, code = launch('facts', ranks=w); print('facts', w, code, flush=True)
    if code: sys.exit(err[-3000:])
    D[f'facts {w}'] = json.loads(out.strip().splitlines()[-1])
    out, err, code = launch('facts_more', ranks=w); print('facts_more', w, code, flush=True)
    if code: sys.exit(err[-3000:])
    D[f'more {w}'] = json.loads(out.strip().splitlines()[-1])
json.dump(D, open(H + '/l20.json', 'w'), indent=1); shutil.rmtree(run)
