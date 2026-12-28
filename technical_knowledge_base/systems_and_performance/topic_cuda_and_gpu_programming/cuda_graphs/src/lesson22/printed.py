"""Every listing of the lesson, cut out of the built page and run as printed: the whole programs, and the pieces in place of the same lines, with what the text says about them.
Called by run.sh printed (needs CARD_NAME); output in out/printed.txt. Programs are built outside the repository."""
import html, os, re, subprocess
H = os.path.dirname(os.path.realpath(__file__)); D = os.path.expanduser('~/kb_data/cuda/review_work/l22/build/page'); os.makedirs(D, exist_ok=True)
page = open(H + '/../../index.html').read(); t = page[page.index('id="t-read"'):page.index('id="t-more"')]
P = [html.unescape(re.sub(r'<[^>]+>', '', p)) for p in re.findall(r'<pre class="gr-code[^"]*">(.*?)</pre>', t, re.S)]
get = lambda *a: next(p for p in P if all(x in p for x in a) and '#include' not in p and 'import torch' not in p); cu = next(p for p in P if '#include' in p); py = next(p for p in P if 'import torch' in p and 'kept' in p); log = []
M = os.path.realpath(H + '/../../../../topic_pytorch_ecosystem/src/model'); sh = lambda c: subprocess.run(f'. ~/kb_data/cuda/env.sh; export PYTHONPATH={M}; ' + c, shell=True, executable='/bin/bash', capture_output=True, text=True, cwd=D)
def keep(name, r, want): assert r.returncode == 0 and re.search(want, r.stdout), (name, r.stdout, r.stderr[-900:]); log.append(f'== {name}\n{r.stdout.rstrip()}')
def go(name, src, want): open(f'{D}/{name}.cu', 'w').write(src); r = sh(f'nvcc -arch=sm_120 {name}.cu -o {name}'); assert r.returncode == 0, (name, r.stderr[-1500:]); keep(name, sh(f'card ./{name}'), want)
def run(name, src, want): open(f'{D}/{name}.py', 'w').write(src); keep(name, sh(f'card python {name}.py'), want)
def sub(s, a, b, new): i = s.index(a); j = s.index(b, i); return s[:i] + new + '\n' + s[j:]
right = r'after recording: +x\[5\] = 0\nafter making ready: x\[5\] = 0\nafter start 1: +x\[5\] = 100\nafter start 2: +x\[5\] = 200\nafter start 3: +x\[5\] = 300'
go('whole', cu, right)
s = sub(cu, '  cudaGraph_t graph;', '  printf("after recording', get('cudaStreamBeginCapture(s', 'add_one')); s = sub(s, '  cudaGraphExec_t ready;', '  printf("after making', get('cudaGraphInstantiate')); s = sub(s, '    CHECK(cudaGraphLaunch', '    printf("after start', get('cudaGraphLaunch(ready')); assert s != cu; go('pieces', s, right)
o = open(H + '/outside.cu').read(); go('outside', sub(o, '  CHECK(cudaStreamBeginCapture', '  printf("after recording', get('// WRONG', 'add<<<')), r'= 10\n.*= 111\n.*= 212\n.*= 313')
want = r'read at once: +(.*)\nkept as new: +:{40}\nkept as clone: \1\n'; run('write_text', py, want)
s = sub(py, '@torch.no_grad()', '\nside = torch', get('def write()')); g = get('graph.replay()   ', 'CUDAGraph'); s = sub(s, 'side = torch', '\nids = []', g.replace('graph = torch', 'window.copy_(start)\ngraph = torch').rsplit('\n\n', 1)[0]); s = sub(s, 'kept = []', 'print("kept as new', get('# WRONG', 'kept')); i = s.index('print("kept as new'); s = s[:i] + sub(s[i:], 'kept = []', 'print("kept as clone', get('kept.append(new.clone())')); run('write_text_pieces', s, want)
sv = next(p for p in P if 'def next_characters' in p and 'import torch' in p); want2 = r'wrong batches of 32: 0\n'; run('server', sv, want2); q = sub(sub(sv, 'graphs = {}', '\ndef next_characters', get('graphs = {}')), 'def next_characters', '\ndef some_texts', get('def next_characters')); run('server_pieces', q, want2)
run('test_piece', py[:py.index('for first in (0')] + get('for first in (0'), r'equal: True\nequal: True\nequal: True')
run('two_streams', 'import torch\nx = torch.zeros(4096, device="cuda"); s = torch.cuda.Stream()\n' + get('def three()') + '\ngraph = torch.cuda.CUDAGraph()\nwith torch.cuda.graph(graph): three()\ntorch.cuda.synchronize(); print(x[5].item())\nfor _ in range(3): graph.replay(); torch.cuda.synchronize(); print(x[5].item())', r'^0\.0\n111\.0\n222\.0\n333\.0')
i = py.index('graph = torch.cuda.CUDAGraph()'); run('ask', 'import time\n' + py[:i] + 'for _ in range(50): write()\n' + get('orders {'), r'orders \d+ µs, all \d+ µs')
run('your_turn_3', re.sub(r'(def write\(\):.*\n)', r'\1    global window\n', py).replace('    window.copy_(torch.cat([window[:, 1:], new], 1))', '    window = torch.cat([window[:, 1:], new], 1)'), r'read at once: +(.)\1{39}')
open(H + '/out/printed.txt', 'w').write('\n'.join(log) + '\n'); print('\n'.join(log)); print('ok')
