"""Runs every program of lesson 19 (code/*.py) and the measuring scripts beside it (facts, trace, memory, moments, written, advanced) on the CPU with gloo, this computer only, cards hidden, and writes l19.json.
usage: PY=<the course's python> python3 measure.py      (about 5 minutes; at most 4 processes with 1 thread each)
Two processes write to one screen, so two lines can run into each other: such a pair is put on two lines again (whole()); order and text stay. Folders are removed from error texts."""
import json, os, re, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(H + '/../../..'); PY = os.path.expanduser(os.environ.get('PY', 'python')); run = tempfile.mkdtemp(dir=os.environ.get('SCRATCH'))
ENV = dict(os.environ, PYTHONPATH=f'{H}/code:{H}:{T}/src/model:{T}/src/dist', PYTHONDONTWRITEBYTECODE='1', GLOO_SOCKET_IFNAME='lo', OMP_NUM_THREADS='1', CUDA_VISIBLE_DEVICES='', TORCH_FR_BUFFER_SIZE='20000', DST_SCRATCH=run + '/s'); os.makedirs(run + '/s')
def launch(f, *args, ranks=2):
    p = subprocess.run(['timeout', '-k', '5', '150', 'nice', '-n', '15', PY, '-m', 'torch.distributed.run', '--standalone', '--nproc_per_node', str(ranks), f'{H}/{f}.py', *map(str, args)], cwd=run, env=ENV, stdin=subprocess.DEVNULL, capture_output=True, text=True); return p.stdout, p.stderr, p.returncode
whole = lambda out: '\n'.join(l for l in re.sub(r'(?<=.)(?=rank \d(?::| holds| gathers| keeps| calculates| slopes))', '\n', out).split('\n') if l.strip())
clean = lambda s: re.sub(r'\[/__w/[^\]]*/([\w.]+:\d+)\]', r'[\1]', s).split(' This is typically')[0].rstrip()
D = {'programs': {}, 'card': json.load(open(H + '/l19.json'))['card']}   # the card runs (rank0.py, one_rank.py) are kept
def program(n, *args, ranks=2, key=None):
    out, err, code = launch('code/' + n, *args, ranks=ranks); key = key or ' '.join([n, *args]); D['programs'][key] = {'out': whole(out), 'errors': [l[:8] + clean(l.split(': ', 1)[1]) for l in err.splitlines() if re.match(r'\[rank\d\]: \w*Error', l)], 'exit code': code, 'ranks': ranks}; print(key, code, flush=True)
def single(n, *args): p = subprocess.run(['nice', '-n', '15', PY, f'{H}/code/{n}.py', *map(str, args)], cwd=run, env=ENV, capture_output=True, text=True); D['programs'][' '.join(map(str, [n, *args]))] = {'out': p.stdout.rstrip(), 'errors': p.stderr.splitlines()[-1:] if p.returncode else [], 'exit code': p.returncode, 'ranks': 1}; print(n, *args, p.returncode, flush=True)
def last(f, *a, ranks=2):
    out, err, code = launch(f, *a, ranks=ranks); print(f, *a, code, flush=True)
    if code: sys.exit(err[-3000:])
    return json.loads(out.strip().splitlines()[-1])
for how in ('ddp', 'fsdp'): program('puzzle', how, ranks=4)
program('calls'); program('table'); program('watch', ranks=4); program('part', ranks=4); single('one'); program('train_fsdp'); program('train_fsdp', ranks=4, key='train_fsdp, 4 ranks')
program('early', 'early'); program('early', 'late'); program('alone'); program('norm'); program('sixteen')
program('save', ranks=4); D['files'] = {f: os.path.getsize(f'{run}/ckpt/{f}') for f in sorted(os.listdir(run + '/ckpt'))}
program('load'); program('load', ranks=1, key='load, 1 rank'); single('one_file'); D['files']['whole.pt'] = os.path.getsize(run + '/whole.pt')
D['facts'] = last('facts'); D['trace'] = last('trace', 'blocks', ranks=4); D['trace, one unit'] = last('trace', 'root', ranks=4)
D['memory'] = [last('memory', how, *size, ranks=n) for size in ((256, 4, 8), (512, 4, 8), (512, 8, 2), (256, 16, 2)) for how, n in (('ddp', 4), ('blocks', 4), ('blocks', 2))] + [last('memory', 'root', 256, 4, 8, ranks=4), last('memory', 'view', 512, 8, 2, ranks=4)]
for a in ((512, 2, 1), (512, 4, 1), (512, 8, 2), (256, 4, 8)): single('kept', *a)
D['moments'] = {how: last('moments', how, 256, 4, 8, ranks=4) for how in ('blocks', 'root')}
D['update'] = [last('moments', how, 512, 8, 2, a) for how in ('ddp', 'blocks') for a in ('foreach', 'fused')]
D['16 bits'] = last('moments', 'blocks', 512, 8, 2, 'bf16', ranks=4)
D['again'] = [last('again', ranks=n) for n in (4, 2)]
D['written'] = [last('written', ranks=n) for n in (2, 4)]
json.dump(D, open(H + '/l19.json', 'w'), indent=1)
D['advanced'] = last('advanced', ranks=4); json.dump(D, open(H + '/l19.json', 'w'), indent=1); shutil.rmtree(run)
