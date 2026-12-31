"""Puts programs and recorded runs into the page. Without arguments: writes ../parts/40_js_mo_data.js. With files: prints them with
@@FILE x.py@@ (a program of this folder), @@OUT name@@ (part of a recorded output), @@V name@@ (a value or table rows) filled in, and [[13]], [[13|text]] turned into links to the lessons.
Every value is taken from out/*.txt; an assert stops the build if a run no longer says what the text says."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); W = H + '/../../../src/world'
E = lambda s: html.escape(s, quote=False); num = lambda n: f'{n:,}'; mid = lambda v: sorted(v)[len(v) // 2]
R = lambda n: '\n'.join(l for l in open(f'{H}/out/{n}.txt').read().rstrip().split('\n') if not l.startswith('BOX '))
row = lambda *c: '<tr>' + ''.join(f'<td{" class=n" if i else ""}>{x}</td>' for i, x in enumerate(c)) + '</tr>'
IDS = '3f05c17b0d0d81c5a97ce991644af140 4475c17b0d0d815ca699dade5a253733 3f05c17b0d0d811e99f7cb8c15d12697 4475c17b0d0d816f8e94dc41d28559aa 4475c17b0d0d8157bf2efbb71f7a9f70 3f05c17b0d0d81ed9c18cc47c6bfdf76 4475c17b0d0d8164b36affa084d081e9 4475c17b0d0d81efaec2f17cf36301ce 3f05c17b0d0d81a48892cea154ce950b 4475c17b0d0d8155bc18e5b05fcf1193 4475c17b0d0d81e5b1a8f9e863054e3a 3f05c17b0d0d81209ae9d856695dc958 3f05c17b0d0d8112ad1af99308fa913f 4475c17b0d0d81188b21d574ff840bf8 4475c17b0d0d81f6882cdb12d5166883 3f05c17b0d0d8141be7acc1313570cbf 4475c17b0d0d81e69e79cff7f52356e7 3f05c17b0d0d8156a841e4bf28f11293 4475c17b0d0d81afbed8e5ccee15b277 3f05c17b0d0d8158b029e9b2ba2e161b 4475c17b0d0d81638164fe9c9ed4674d'.split()   # lessons 0 to 20 as in pages.json
def link(m):
    n, text = int(m[1]), m[2] or 'lesson ' + m[1]
    return '{{' + text + '|n:' + IDS[n] + '}}' if n < len(IDS) else text

# ---- the five jobs
slow = [dict(five=re.search(r'step 5000, ([\d.]+) s', b)[1], t=float(re.search(r'step 10000, ([\d.]+) s', b)[1]), per=int(re.search(r'nr_periods (\d+)', b)[1]), thr=int(re.search(r'nr_throttled (\d+)', b)[1]), right=re.search(r'OMP_NUM_THREADS=2\nstep 5000, ([\d.]+) s\nstep 10000, ([\d.]+) s', b).groups()) for b in re.split(r'start \d\n', R('slow'))[1:]]
s = slow[6]; assert len(slow) == 7 and s['t'] == mid([x['t'] for x in slow]) == 4.2 and {x['right'][1] for x in slow} == {'1.3'}
look = R('slow_look'); assert look.strip().startswith('16 Rl') and look.count(' Rl ') == 16; idle = re.search(r'([\d.]+) id', look)[1]
killed = R('killed'); assert re.search(r'epoch 4 done\nexit code 137\nKilled\noom \d+\noom_kill 1', killed)
killed = re.search(r'(epoch 1.*?epoch 4 done)', killed, re.S)[1] + '\nKilled\n# echo $?\n137\n# grep oom /sys/fs/cgroup/memory.events\n' + re.search(r'oom \d+\noom_kill \d', killed)[0]
kr = R('killed_right'); assert 'epoch 8 done\nexit code 0\noom 0\noom_kill 0' in kr
grow = {}
for name, blk in re.findall(r'-- (\w+)\.py\n(.*?)exit code 0', R('killed_grow'), re.S):
    grow[name] = [([int(x) for x in w.split()], int(t), int(g)) for w, t, g in re.findall(r'each worker ([\d ]+)\| trainer (\d+) \| group own data (\d+) MB', blk)]
g = grow['epochs']; r = grow['epochs_right']; assert g[3][2] < 1048.576 < g[4][2] and all(set(x[0]) == {52} and x[2] == 504 for x in r) and all(114 <= x[1] <= 119 for x in g[:5])
stuck = R('stuck_look'); ps = re.search(r'    PID.*?(?=\n\n)', stuck, re.S)[0]; ps = '\n'.join(l[4:] for l in ps.split('\n')); who = [l.split()[:2] for l in ps.split('\n')[1:]]; assert who == [['7', '1'], ['9', '7'], ['10', '7']] and 'worker 0 is 9' in stuck
sched = re.findall(r'^(\d+) 0 1$', stuck, re.M); assert len(sched) == 2 and sched[0] == sched[1] and 'nothing was printed in 30 s' in R('stuck') and stuck.count('futex_wait_queue') == 2 and 'saver_thread (two_workers.py:8)' in stuck
lost = R('lost'); short = int(re.search(r'^(\d+) Dec', lost, re.M)[1]); assert 'step 74 saved' in lost and short < 100003221
err = re.search(r'RuntimeError: PytorchStreamReader.*?central directory\.', lost)[0]
cnt = {}
for name, blk in re.findall(r'-- (\w+)\.py, killed 20 times\n(.*?)\{', R('lost_count'), re.S): cnt[name] = ['whole' if l.split(' ', 2)[2] == 'whole' else 'zero' if l.split()[1] == '0' else 'part' for l in blk.strip().split('\n')]
assert all(len(v) == 20 for v in cnt.values()) and set(cnt['job_right']) == {'whole'} and cnt['job'].count('whole') == 10
batch = R('batch'); berr = re.findall(r'^RuntimeError: unable.*$', batch, re.M)[0]; assert batch.startswith('a batch arrived\na batch arrived\nTraceback') and 'exit code 1' in batch and R('batch_right').count('a batch arrived') == 20; bc = R('batch_count'); assert [bc.count(f': {k} batches') for k in (2, 1, 0)] == [10, 1, 1] and 'most in use 160067584 bytes' in bc
ev = R('lost_events'); assert ev.startswith('exit code 137\noom 0\noom_kill 0'); af = R('after'); assert af.count('exited 137 true') == 1 and af.count('exited 1 false') == 1 and af.count('is not running') == 2
df = R('batch_look').split('\n'); assert '114G' in df[1] and '64M' in df[2] and '1.0G' in df[4]
h = R('healthy'); T = [x for x in re.split(r'(?m)^# (?:\d|all)$', h)]
two = re.findall(r'(    TID STAT.*?)(?=    TID|\Z)', T[1], re.S); assert len(two) == 2
short_ps = lambda t: '\n'.join(l[3:] for l in t.rstrip().split('\n')); assert all(l.startswith('   ') for t in two for l in t.rstrip().split('\n'))
c = T[3].split('\n'); lim = '\n'.join(x for x in c[1:4]); per = re.findall(r'nr_periods (\d+)\nnr_throttled (\d+)', T[3]); assert per[0][1] == per[1][1] == '0' and int(per[1][0]) - int(per[0][0]) == 100
kb = lambda k: int(re.search(rf'^{k}: +(\d+) kB', T[4], re.M)[1]); mb = lambda k: round(k * 1024 / 1e6)
line = lambda k: re.search(rf'^{k}: .*$', T[4], re.M)[0]
fd = dict(l.split(' -> ') for l in T[5].strip().split('\n')); assert T[6].strip().startswith('exit code 0')
job, right = open(H + '/job.py').read(), open(H + '/job_right.py').read(); a = right.index('    with open('); z = right.index('    print("step"'); assert right[:a] + '    torch.save((step, model), "ckpt.pt")\n' + right[z:] == job

OUT = {
 'slow': f"step 5000, {s['five']} s\nstep 10000, {s['t']} s", 'slow stat': f"# grep nr_ /sys/fs/cgroup/cpu.stat\nnr_periods {s['per']}\nnr_throttled {s['thr']}", 'slow right': f"step 5000, {s['right'][0]} s\nstep 10000, {s['right'][1]} s",
 'slow look': '# ps -L -C python3 -o stat= | sort | uniq -c\n     ' + look.strip().split('\n')[0].strip(), 'killed': '\n'.join(killed.split('\n')[:5]), 'killed full': killed, 'killed right': '# python3 epochs_right.py\nepoch 1 done\n...\nepoch 8 done',
 'stuck ps': '# ps -C python3 -o pid,ppid,stat,time,wchan:20,args\n' + ps + '\n# cat /proc/9/schedstat; sleep 5; cat /proc/9/schedstat\n' + '\n'.join(x + ' 0 1' for x in sched), 'stuck spy': re.search(r'work \(two_workers.py:11\)', stuck)[0], 'stuck right': R('stuck_right'),
 'lost error': err, 'lost full': f"# timeout -s KILL 6 python3 job.py\n...\nstep 74 saved\nKilled\n# echo $?\n137\n# python3 job.py\nTraceback (most recent call last):\n  File \"/work/job.py\", line 7, in <module>\n...\n{err} ...\n# echo $?\n1", 'lost ls': f'# ls -l ckpt.pt\n{short} ckpt.pt        (the other columns left out)',
 'batch error': berr, 'batch full': '# python3 first_batch.py\na batch arrived\na batch arrived\nTraceback (most recent call last):\n...\n' + berr + '\n# echo $?\n1', 'batch df': '# df -h / /dev/shm\n' + '\n'.join(df[:3]),
 'h1': '# ps -L -o tid,stat,time,wchan:20,comm -p 9\n' + short_ps(two[0]) + '\n\nthe same command, 10 seconds later:\n' + short_ps(two[1]),
 'h2': '# cd /sys/fs/cgroup; cat cpu.max memory.max pids.max\n' + lim + '\n# grep nr_ cpu.stat; sleep 10; grep nr_ cpu.stat\n' + '\n'.join(f'nr_periods {x}\nnr_throttled {y}' for x, y in per),
 'h3': "# grep -E '^(Rss|Pss|Private)' /proc/9/smaps_rollup\n" + '\n'.join(line(k) for k in ('Rss', 'Pss', 'Private_Clean', 'Private_Dirty')),
 'h4': '# ls -l /proc/9/fd\n' + '\n'.join(f'{k} -> {fd[k]}' for k in ('1', '4', '13', '8')),
 'h5': '# echo $?\n0\n# grep oom /sys/fs/cgroup/memory.events\noom 0\noom_kill 0'}
assert 'step 74 saved' in lost and 'oom 0\noom_kill 0' in T[3]
def course():
    src = open(W + '/world_draw.js').read(); m = src.index('COURSE={parts:') + 7; one = json.loads; block = src[m:src.index(']};', m) + 1]
    parts = [one(x) for x in re.findall(r'\{"n": \d+, "name".*?"lessons": \[[\d, ]+\]\}', block)]; L = {x['n']: x for x in map(one, re.findall(r'\{"n": \d+, "title".*?\}', block))}; assert len(parts) == 6 and sorted(L) == list(range(22)) == sorted(n for p in parts for n in p['lessons'])
    li = lambda n: f'<li{" class=cur" if n == 21 else ""}><b>{n}</b><span>' + (f'[[{n}|{E(L[n]["title"])}]]' if n < 21 else f'<strong>{E(L[n]["title"])}</strong>') + f'<details class="mo-an"><summary>{E(L[n]["question"])}</summary>{E(L[n]["slogan"])}</details></span></li>'
    return '<div class="osw-map">' + ''.join(f'<div class="pt" style="--pc:var(--c{p["n"]})"><h4><span class="osw-no">{p["n"]}</span>{E(p["name"])}</h4><ol>' + ''.join(map(li, p['lessons'])) + '</ol></div>' for p in parts) + '</div>'
V = {'thr': s['thr'], 'per': s['per'], 'slow lo': min(x['t'] for x in slow), 'slow hi': max(x['t'] for x in slow), 'rss': mb(kb('Rss')), 'priv': mb(kb('Private_Clean') + kb('Private_Dirty')), 'short': num(short),
 'grow rows': '\n'.join(row(i + 1, f'{min(x[0])} to {max(x[0])} MB', ('<b>' if i == 4 else '') + num(x[2]) + ' MB' + ('</b>' if i == 4 else '')) for i, x in enumerate(g[:5])),
 'lost rows': '\n'.join(row(n, *[cnt[k].count(w) for w in ('whole', 'zero', 'part')]) for k, n in (('job', '<code>job.py</code>, saves in place'), ('job_right', '<code>job_right.py</code>, saves beside'))),
 'safe lines': E('\n'.join(l[4:] for l in right[a:z].rstrip().split('\n'))), 'course': course(), 'idle': idle, 'sched': num(int(sched[0]))}
# ---- the six cases of Practice
cpu = {}
for q, n, blk in re.findall(r'-- --cpus ([\d.]+), threads (\d) .*?\n(.*?)(?=-- --cpus|start \d|\Z)', R('case_cpu'), re.S):
    m = re.search(r'torch threads = (\d+)\nstep time: median (\d+) ms.*?nr_periods (\d+), nr_throttled (\d+).*?usage_usec (\d+)\n.*?involuntary (\d+)', blk, re.S); cpu.setdefault((q, n), []).append([int(x) for x in m.groups()])
assert all(len(v) == 3 for v in cpu.values()); md = lambda k, i: mid([x[i] for x in cpu[k]])
assert all(x[2] == x[3] for k in (('0.5', '2'), ('1', '0')) for x in cpu[k])
st = {}
for w, t, p in re.findall(r'num_workers=(\d): (\d+) ms per step; waiting for data (\d+)%', R('case_starve')): st.setdefault(w, []).append((int(t), int(p)))
mem, pid = R('case_memerr'), R('case_pids'); assert mem.startswith('0\n') and 'Unable to allocate 1.00 TiB' in mem and mem.count('granted\n') == 2 and re.search(r'^24\n15\nprocess \d+ has 5 threads\nprocess \d+ has 4 threads\nprocess \d+ has 4 threads', pid) and 'max 1' in pid and '2 workers: most threads 13 = 5 4 4\n' in pid and '16 workers: most threads 83 = 19' + ' 4' * 16 in pid and pid.count("4 workers, OMP_NUM_THREADS '': exit code 0") == 1 and "5 workers, OMP_NUM_THREADS '': exit code 1" in pid and "16 workers, OMP_NUM_THREADS '1': exit code 1 BlockingIOError" in pid
spy = {k: int(n) for n, k in re.findall(r'^ +(\d+) starve.py:(\d+)', R('spy'), re.M)}; assert spy == {'21': 32, '19': 6, '34': 2}
V |= {'cpu rows': '\n'.join(row(n, f'{md(k, 0)}', f'{md(k, 1)} ms', f'{md(k, 3)} of {md(k, 2)}', f'{md(k, 4) / 1e6:.1f} s') for k, n in ((('2', '2'), '<code>--cpus 2</code>'), (('0.5', '2'), '<code>--cpus 0.5</code>'))),
 'thread rows': '\n'.join(row(n, f'{md(k, 0)}', f'{md(k, 1)} ms', f'{md(k, 3)} of {md(k, 2)}', f'{md(k, 4) / 1e6:.1f} s', num(md(k, 5))) for k, n in ((('1', '0'), 'PyTorch chooses'), (('1', '1'), '<code>torch.set_num_threads(1)</code>'))),
 'starve rows': '\n'.join(row(w, f'{mid([x[0] for x in v])} ms', f'{mid([x[1] for x in v])}%') for w, v in st.items()),
 'rss12': num(int(re.findall(r'VmRSS:\s+(\d+) kB', mem)[1]) * 1024 // 1000000)}
OUT |= {'mem1': '$ python3 -c "import numpy as np; np.zeros(1 << 40, dtype=np.uint8)"\n...\n' + re.search(r'numpy.*1\.00 TiB.*', mem)[0], 'pids': '    self.pid = os.fork()\nBlockingIOError: [Errno 11] Resource temporarily unavailable'}
FILES = {n for n in os.listdir(H) if n.endswith('.py')}
def file(n): assert n in FILES, n; return E(open(f'{H}/{n}').read().rstrip())
def some(m):   # @@LINES x.py 4,6-7@@: these lines of the program, with their numbers
    L = open(f'{H}/{m[1]}').read().split('\n'); return E('\n'.join('...' if x == '.' else f'{i:>2}  {re.sub(" {4,}#", "    #", L[i - 1])}' for x in m[2].split(',') for i in (range(int(x.split('-')[0]), int(x.split('-')[-1]) + 1) if x != '.' else [0])))

if len(sys.argv) > 1:
    import lookup, practice
    V |= lookup.V | practice.V
    for p in sys.argv[1:]:
        x = open(p).read()
        x = re.sub(r'@@V ([^@]+)@@', lambda m: str(V[m[1]]), x); x = re.sub(r'@@LINES (\S+) ([\d,.-]+)@@', some, x); x = re.sub(r'@@FILE ([^@]+)@@', lambda m: file(m[1]), x); x = re.sub(r'@@OUT ([^@]+)@@', lambda m: E(OUT[m[1]]), x)
        sys.stdout.write(re.sub(r'\[\[(\d+)(?:\|([^\]]+))?\]\]', link, x))
else:
    data = dict(ids=IDS, grow=[x[2] for x in g[:7]], right=[x[2] for x in r[:7]], limit=1048.576, lost=cnt)
    open(H + '/../parts/40_js_mo_data.js', 'w').write('// written by src/lesson21/fill.py from the recorded runs; do not edit by hand\nwindow.MOD=' + json.dumps(data, separators=(',', ':')) + ';\n')
