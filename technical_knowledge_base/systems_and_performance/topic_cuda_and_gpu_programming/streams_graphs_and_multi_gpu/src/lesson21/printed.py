"""Every listing of the lesson, cut out of the built page, built and run as printed: the whole program, the pieces in place of the same lines, and the variants that the text only tells (one queue, wait below the launch, CUDA_DEVICE_MAX_CONNECTIONS).
Called by run.sh printed (needs CARD_NAME); output in out/printed.txt. Programs are built outside the repository."""
import html, os, re, subprocess
H = os.path.dirname(os.path.realpath(__file__)); D = os.path.expanduser('~/kb_data/cuda/review_work/l21/build/page'); os.makedirs(D, exist_ok=True)
page = open(H + '/../../index.html').read(); t = page[page.index('id="t-read"'):page.index('id="t-adv"')]
P = [html.unescape(re.sub(r'<[^>]+>', '', p)) for p in re.findall(r'<pre class="qs-code[^"]*">(.*?)</pre>', t, re.S)]
get = lambda *a: next(p for p in P if all(x in p for x in a) and '#include' not in p); whole = next(p for p in P if '#include' in p); log = []
sh = lambda c: subprocess.run('. ~/kb_data/cuda/env.sh; ' + c, shell=True, executable='/bin/bash', capture_output=True, text=True, cwd=D)
def go(name, src, want, times=1, env=''):
    open(f'{D}/{name}.cu', 'w').write(src); r = sh(f'nvcc -arch=sm_120 {name}.cu -o {name}'); assert r.returncode == 0, (name, r.stderr[-1500:])
    for i in range(times):
        r = sh(f'{env} card ./{name}'); assert r.returncode == 0 and re.search(want, r.stdout), (name, r.stdout, r.stderr[-500:]); log.append(f'== {name}\n{r.stdout.rstrip()}')
right = r'(?s)' + ''.join(rf'batch {b}: right\n' for b in range(1, 9))
a, b = whole.index('  for (int b = 0; b < batches; b++) {\n    int k'), whole.index('  CHECK(cudaDeviceSynchronize());\n  double time')
swap = lambda loop: whole[:a] + loop + '\n' + whole[b:]
go('whole', whole, right, 2); go('loop', swap(get('for (int b', 'has the batch arrived')), right)
go('loop_wrong', swap(get('WRONG')), 'numbers are wrong')
work = get('__global__ void work'); assert all(l in whole for l in work.split('\n'))
start = get('cudaStream_t copies, kernels;'); assert '// two variables' in start
s = whole.replace('  cudaStream_t copies, kernels;\n  CHECK(cudaStreamCreate(&copies));\n  CHECK(cudaStreamCreate(&kernels));\n', '\n'.join(start.split('\n')[:3]) + '\n'); assert s != whole; go('stream_pieces', s, right)
two = [l for l in get('put the mark behind the copy').split('\n') if not l.startswith('//')]; s = whole.replace('    CHECK(cudaEventRecord(arrived[k], copies));\n', two[0] + '\n').replace('    CHECK(cudaStreamWaitEvent(kernels, arrived[k]));\n', two[1] + '\n'); go('two_lines', s, right)
one = re.sub(r'\bcopies\b(?=\)\);|, |\);)', 'kernels', whole[a:b]); s = re.sub(r'(?m)^.*cudaStreamWaitEvent.*\n', '', swap(one.rstrip('\n'))); go('one_queue_no_wait', s, right)
ln = '    CHECK(cudaStreamWaitEvent(kernels, arrived[k]));\n'; s = whole.replace(ln, '').replace('17, 8000);\n', '17, 8000);\n' + ln); go('wait_below', s, 'numbers are wrong', 1)
src = open(H + '/source.cu').read(); piece = get('cudaMemcpyAsync(c, h'); i = src.index('  CHECK(cudaMemcpyAsync(c, h'); go('source', src[:i] + piece + '\n}\n', r'card: 5\n')
L = piece.split('\n'); w = [k for k, l in enumerate(L) if 'cudaEventSynchronize' in l]; go('source_no_first', src[:i] + '\n'.join(L[:w[0]] + L[w[0] + 1:]) + '\n}\n', r'card: 0\n'); go('source_no_second', src[:i] + '\n'.join(L[:w[1]] + L[w[1] + 1:]) + '\n}\n', r'card: -1\n')
pin = get('cudaMallocHost(&h, bytes)').split('\n'); s = src.replace('float *h, *back', pin[0] + '\n  float *back').replace('  CHECK(cudaMallocHost(&h, bytes));', pin[1]).replace('printf("the last', 'cudaFreeHost(h);\n  printf("the last'); go('pinned_piece', s, r'card: 5\n')
mk = get('cudaEventCreate(&arrived'); i = whole.index('  cudaEvent_t arrived[2]'); go('marks', whole[:i] + mk + '\n' + mk.replace('arrived', 'done') + '\n' + whole[whole.index('  work<<<n / 256, 256, 0, kernels>>>(x[0]'):], right)
py = open(H + '/pool.py').read(); ps = get('copies = torch.cuda.Stream()'); q = re.sub(r'main = .*\ncopies = .*', lambda m: ps, py); assert q != py; py = q; lp = get('for batch in batches'); rec = get('x.record_stream(main)').strip()
q = re.sub(r'for batch in batches:[\s\S]*?    del x\n', lambda m: lp + '\n', py); assert q != py
fixed = re.sub(r'for batch in batches:[\s\S]*?    del x\n', '''two = [torch.empty(n, device="cuda") for _ in range(2)]; done = [torch.cuda.Event(), torch.cuda.Event()]
for b, batch in enumerate(batches):
    x = two[b % 2]
    copies.wait_event(done[b % 2])
    with torch.cuda.stream(copies): x.copy_(batch, non_blocking=True)
    main.wait_stream(copies)
    results.append(work(x))
    main.record_event(done[b % 2])
''', py)
for name, text, want in (('pool_two_places', fixed, r'(?s)(batch \d: 0 wrong\n){8}'), ('pool', q, 'for example 8'), ('pool_record', q.replace('    main.wait_stream(copies)\n', '    main.wait_stream(copies)\n    ' + rec + '\n'), r'(?s)(batch \d: 0 wrong\n){8}')):
    open(f'{D}/{name}.py', 'w').write(text); r = sh(f'card python {name}.py'); assert re.search(want, r.stdout), (name, r.stdout, r.stderr[-800:]); log.append(f'== {name}\n{r.stdout.rstrip()}')
r = sh('CUDA_DEVICE_MAX_CONNECTIONS=16 card ../more'); l = [x for x in r.stdout.split('\n') if x.startswith('streams')]; log.append('== more, CUDA_DEVICE_MAX_CONNECTIONS=16\n' + '\n'.join(l)); f = lambda n: float(re.search(rf'streams {n} \| stream by stream (\d+)', r.stdout)[1]); assert f(16) < 1.2 * f(1) < f(32), l
open(H + '/out/printed.txt', 'w').write('\n'.join(log) + '\n'); print('\n'.join(log)); print('ok')
