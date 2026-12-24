"""Everything that lesson 21 prints or counts, on torch 2.16.0, on the CPU. Writes l21.json.   python -B measure.py   (about 3 minutes; needs a C++ compiler and ninja)
Every program in code/ runs as a file of its own in a temporary folder, beside lesson 7's gpt.py, page.py and alice.txt; so do grid.py (what opcheck and gradcheck say about eight operators) and seen.py (who sees which code) and real.py (the real compiler and its cache).
compare.py (the two trainings, seeds 0 to 3) and arms.py and early.py (what the wrong rule does in the norm) are run apart and write compare.json, arms.json and early.json."""
import json, os, re, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(H + '/../../..'); W = T + '/src/world'
sys.path.insert(0, W); from ptw import scrub
tmp = tempfile.mkdtemp()
for d in (T + '/a_small_gpt/src/lesson7/code', H + '/code', H):
    for f in os.listdir(d):
        if f.endswith('.py'): shutil.copy(f'{d}/{f}', tmp)
shutil.copy(T + '/src/model/data.txt', tmp + '/alice.txt')
env = {**os.environ, 'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '4', 'TORCH_EXTENSIONS_DIR': tmp + '/ext', 'TORCHINDUCTOR_CACHE_DIR': tmp + '/ind', 'PATH': os.path.dirname(sys.executable) + ':' + os.environ['PATH']}
def program(name, *args):
    r = subprocess.run([sys.executable, '-B', name + '.py', *args], capture_output=True, text=True, cwd=tmp, env=env)
    out = {'out': scrub(r.stdout.rstrip('\n'))}
    if r.returncode: out['error'] = scrub([l for l in r.stderr.split('\n') if re.match(r'[\w.]*(Error|Exception)\b', l)][-1])
    m = re.search(r'Explanation: (.*)', r.stderr)
    if m: out['explanation'] = scrub(m.group(1))
    w = re.search(r'UserWarning: (cpp::square.*?)\(Triggered', r.stderr, re.S)
    if w: out['warning'] = w.group(1).strip()
    w = re.search(r'UserWarning: (Dynamo does not know how to trace.*)', r.stderr)
    if w: out['compiler warning'] = scrub(w.group(1).strip())
    print(name, *args, '|', out['out'][-160:].replace('\n', ' / '), '|', out.get('error', '')[:120], flush=True); return out
SKIP = {'op_a', 'op_b', 'small', 'norm', 'own_cpp', 'whole_op', 'pieces'}
D = {'programs': {f[:-3]: program(f[:-3]) for f in sorted(os.listdir(H + '/code')) if f.endswith('.py') and f[:-3] not in SKIP}}
for way in ('plain', 'bare', 'fake', 'whole'): D['programs']['pieces ' + way] = program('pieces', way)
D['seen'] = json.loads(program('seen')['out'].split('\n')[-1]); D['real'] = json.loads(program('real')['out'].split('\n')[-1]); D['grid'] = json.loads(program('grid')['out'].split('\n')[-1]); D['limits'] = json.loads(program('limits')['out'].split('\n')[-1]); D['facts'] = json.loads(program('facts')['out'].split('\n')[-1])
D['torch'] = subprocess.run([sys.executable, '-c', 'import torch; print(torch.__version__)'], capture_output=True, text=True).stdout.strip(); assert D['torch'].startswith('2.16.0')
s = json.dumps(D, indent=1); assert '/home/' not in s and tmp not in s; open(H + '/l21.json', 'w').write(s)
