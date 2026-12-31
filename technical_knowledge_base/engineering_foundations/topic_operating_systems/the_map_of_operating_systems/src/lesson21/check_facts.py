"""Looks up every number, command and sentence that this page takes from a lesson in the Reading tab of that lesson as built. usage: python3 check_facts.py
Also: the programs printed on the page are the files that ran, and the look-up rows are still those of the lessons (collect.py check)."""
import html, os, re, subprocess, sys
H = os.path.dirname(os.path.realpath(__file__)); T = H + '/../../../'; sys.path.insert(0, H); sys.dont_write_bytecode = True
from collect import DIRS
def text(d):
    s = open(f'{T}{d}/index.html').read(); a = s.index('id="t-read"'); ends = [m.start() for m in re.finditer(r'<div class="tab" id="t-', s) if m.start() > a]; s = s[a:ends[0]]
    s = re.sub(r'<(script|style|svg).*?</\1>', ' ', s, flags=re.S); return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'</(td|th|p|li|h\d|div)>', ' ', s)))).replace('’', "'")
F = {0: ['What is shared here? And who is waiting for it?', '190 calls'], 1: ['0.8 ns', '46 ns', '270 ns'], 2: ['137', '127', '--init'],
 3: ['prefetch_factor=2', '--shm-size', '/dev/shm', '65,536', 'pipefail', 'clone()', '1,024'], 4: ['130', '143', 'docker stop', '10 s', '30 s', 'exec'],
 5: ['0.8 µs', 'schedstat', 'taskset -acp', 'loadavg', '3 ms'], 7: ['OMP_NUM_THREADS', '75 ms', 'nr_throttled', 'cpu.max', 'busy waiting', '12.5 ms', '87.5'],
 8: ['139', 'segfault', 'TLB'], 9: ['4,096 bytes', '0.5 to 0.8 microseconds', '0.5 MB of its own', '50 MB', '1,600 MB', 'use 200 MB together', '32 bytes', 'smaps_rollup', 'reference count'],
 10: ['oom_kill', 'OOMKilled', 'memory.events', 'memory.stat', 'vmstat 1', 'overcommit_memory', 'free --mega', 'memory.current', 'dmesg'], 11: ['PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True', 'reserved but unallocated', 'tracemalloc'],
 12: ['8.5 billionths', 'futex', 'GIL'], 13: ['futex_wait_queue', 'py-spy dump --pid', 'faulthandler', 'forkserver', 'ps -L -o tid,stat,wchan:20 -p'], 14: ['52 to 54 KB', '330 microseconds', '0.08', '10,000 connections'],
 15: ['10,240,000', '19,416', 'about 50 microseconds', 'lsof +L1', 'df -i', 'read_bytes'], 16: ['5.5 ms', 'central directory', 'rename', 'end of the file is missing'],
 17: ['483,381,976', '483 MB'], 18: ['pids.events', '124', 'filter', 'memory.max'], 19: ['about 1.3 microseconds', 'about 1.1 seconds', '190 MB', 'about 9 thousandths of a second', '1.3 microseconds'], 20: []}
bad = 0; n = 0
for k, L in F.items():
    t = text(DIRS[k])
    for x in L: n += 1; bad += x not in t; x in t or print('lesson', k, 'does not say:', x)
s = html.unescape(re.sub(r'<b>|</b>', '', open(H + '/../../index.html').read()))
for f in ('steps', 'epochs', 'two_workers', 'job', 'first_batch'): n += 1; ok = open(f'{H}/{f}.py').read().rstrip() in s; bad += not ok; ok or print(f, 'on the page differs from the file')
# exit codes: each row of the page's table against the place of the lesson that explains it: (code, lesson, words that must stand within 160 characters of it)
rows = dict(re.findall(r'<tr><td>(\d+)[^<]*</td><td>(.*?)</td>', s[s.index('<h2>Exit codes</h2>'):s.index('The commands, by question')], re.S)); assert set(rows) == {'0', '1', '124', '126', '127', '130', '134', '135', '137', '139', '143'}, rows.keys()
for code, k, w in (('124', 18, 'timeout'), ('127', 2, 'no such program|not found|does not exist'), ('130', 4, 'Ctrl-C|INT'), ('135', 9, '[Bb]us error'), ('137', 10, 'KILL|Killed'), ('139', 8, '[Ss]egmentation|SIGSEGV'), ('143', 4, 'TERM')):
    t = text(DIRS[k]); n += 1; ok = any(re.search(w, t[max(0, m.start() - 160):m.end() + 160]) for m in re.finditer(rf'(?<![\d,.]){code}(?![\d,.]\d)', t)); bad += not ok; ok or print('lesson', k, 'does not explain exit code', code)
rec = open(H + '/out/codes.txt').read(); n += 3   # 126, 134 and 255 stand in no Reading tab: they are from our own run
for x in ('os.abort: 134', 'no right to execute: 126', 'sys.exit(-1): 255'): ok = x in rec; bad += not ok; ok or print('codes.txt:', x)
# numbers taken from other records, each looked up in its own row
raw = H + '/../../../src/debug/raw/'
for f0, x in (('cpu_2.txt', 'step time: median 138 ms'), ('cpu_half.txt', 'step time: median 701 ms'), ('cpu_half.txt', 'nr_periods 140, nr_throttled 140'), ('swap.txt', '700 MiB working set, pass 1:  11.66 s, major faults 23674, swap in use 255 MiB')):
    if os.path.exists(raw + f0): n += 1; ok = x in open(raw + f0).read(); bad += not ok; ok or print(f0, 'does not say', x)   # the root's raw folder may be cut later
def near(row, *w):   # the words must stand in one table row or paragraph of this page that contains `row`
    global n, bad
    n += 1; ok = any(row in b and all(x in b for x in w) for b in re.findall(r'<(?:tr|p|li)\b[^>]*>.*?</(?:tr|p|li)>', s, re.S)); bad += not ok; ok or print('no row or paragraph with', row, w)
near('5 + 2 × 4 = 13', '19 + 16 × 4 = 83', '3 of its own'); near('9 × 480', '4,320 MB', '4,295 MB'); near('52 + 128', '180 MB', '1,080 MB'); near('138 ms', '701 ms', 'Linux 5.10'); near('160 MB was also', '67 MB'); near('38 of 40 dumps', 'next(loader)')
for x in ('walk_tree.py',): n += 1; c = subprocess.run([sys.executable, '-B', H + '/' + x], capture_output=True, text=True); print(c.stdout.strip().split('\n')[-1]); bad += c.returncode
# sums printed on the page
for a, b in ((200 / 16, 12.5), (100 - 12.5, 87.5), (round(4.2 / 1.3, 1), 3.2), (4_000_000 * 32 / 1e6, 128), (6 * 128, 768), ((2 * 2 + 1) * 32, 160), (10 * 2.5e6 * 4 / 1e6, 100), (52 + 128, 180), (6 * 180, 1080), (9 * 480, 4320), (3 + 2, 5), (3 + 16, 19), (19 + 16 * 4, 83), (round(64 * 1024**2 / 1e6), 67), (round(1000 * 1024**2 / 1e6), 1049), (100_000 * 270e-9 * 1e3, 27), (100_000_000 // 4096, 24414), (round(24414 * .6e-3), 15), (round(190 * .27), 51), (round(5.5 / 25.5 * 100), 22), (15 * 32, 480), (round(4 * 1024**3 / 1e6), 4295), (400 / 16, 25), (20 + 8 * 20, 180), (5 + 2 * 4, 13)): n += 1; bad += abs(a - b) > 1e-6; abs(a - b) > 1e-6 and print('sum', a, b)
c = subprocess.run([sys.executable, H + '/collect.py', 'check'], capture_output=True, text=True); print(c.stdout.strip()); bad += c.returncode
print(n, 'facts and sums,', bad, 'problems'); sys.exit(bool(bad))
