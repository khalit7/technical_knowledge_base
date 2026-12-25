"""The programs of lesson 17 that need no card, on the CPU with 4 threads; writes cpu.json. PYTHONPATH: src/world, src/model and running_on_a_gpu/src/lesson11/code of the course, and lesson17/code.
Also: what PyTorch says about breaks and recompiles by itself and with TORCH_LOGS, the counts of facts.py, the puzzle on the CPU."""
import json, os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); C = H + '/code'
def scrub(s): return re.sub(r'\b(?:tech_knowledge_base_topic2|technical_knowledge_base)/(?:[\w.-]+/)*', '', re.sub(r'(?<![\w/:.])(?:/[\w.+@~-]+)+/(?=[\w.+-])', '', s))
def run(args, log=None, fail=False, **env):
    with tempfile.TemporaryDirectory() as t:       # an empty cache folder each time
        r = subprocess.run([sys.executable, '-B', *args], cwd=C, capture_output=True, text=True, env={**os.environ, 'CUDA_VISIBLE_DEVICES': '', 'TORCHINDUCTOR_CACHE_DIR': t, 'OMP_NUM_THREADS': '4', **({'TORCH_LOGS': log} if log else {}), **env})
    if bool(r.returncode) != fail: raise SystemExit(r.stderr)
    return scrub(r.stdout).rstrip('\n'), re.sub(r'(?m)^[A-Z]\d{4} [\d:.]+ \d+ (?:\S+/)*(\S+\]) ?', r'\1 ', scrub(r.stderr)).rstrip('\n')
def walk():
    o, r = run(['../walk.py'], log='recompiles'); return {'out': o, 'steps': r[r.index('STEPS float'):]}
def facts(): out = run(['../facts.py'])[0]; return json.loads(out[out.rindex('JSON ') + 5:])
if sys.argv[1:] == ['facts']: R = json.load(open(H + '/cpu.json')); R['facts'] = json.loads(re.sub(r'(?:/[\w.+@~-]+)+/(?=[\w.+-]+\.py)', '', json.dumps(facts()))); json.dump(R, open(H + '/cpu.json', 'w'), indent=1); sys.exit()
if sys.argv[1:] == ['walk']:      # only the two programs added last
    R = json.load(open(H + '/cpu.json')); R['number'] = run(['number.py'])[0]; R['rounds'] = run(['rounds.py'])[0]; R['piece'] = run(['piece.py'])[0]; R['walk'] = walk(); json.dump(R, open(H + '/cpu.json', 'w'), indent=1); sys.exit()
R = {'walk': walk()}
for n in ('cut', 'find', 'calls', 'number', 'rounds', 'piece'): R[n], R[n + ', stderr'] = run([n + '.py'])
R['alarm'] = run(['alarm.py'], fail=True)[1]
R['graph_breaks'] = run(['-c', 'import torch, watched\nfrom model import *\ntorch.compile(make_model(), backend="eager")(*get_batch(GPTConfig()))'], log='graph_breaks')[1]
R['recompiles'] = run(['calls.py'], log='recompiles')[1]
S = '''import torch, logging
@torch.compile(backend="eager")
def f(x, v=0):
    %s
    return x * 2
for i in range(12): f(torch.ones(3 + %s), %s)'''
R['said by itself'] = {k: run(['-c', S % v])[1] for k, v in {'print of a text': ('print("a")', '0', '0'), 'print of a tensor': ('print(x.max())', '0', '0'), 'item': ('x = x * x.max().item()\n    print("a")', '0', '0'), 'if': ('if x.max() > 9: x = x / 2', '0', '0'),
    'logging': ('logging.getLogger("a").info("a")', '0', '0'), 'another size': ('pass', 'i', '0'), 'another number': ('x = x * v', '0', '1.5 + i'), 'more than 8 versions': ('for _ in range(v): x = x * x', '0', 'i')}.items()}
R['facts'] = facts()
out, err = run(['../counts.py']); R['counts'] = json.loads(out[out.rindex('JSON ') + 5:])
R['puzzle'] = [run(['puzzle.py']) for _ in range(3)]
R = json.loads(re.sub(r'(?:/[\w.+@~-]+)+/(?=[\w.+-]+\.py)', '', json.dumps(R)))
json.dump(R, open(H + '/cpu.json', 'w'), indent=1); print('written')
