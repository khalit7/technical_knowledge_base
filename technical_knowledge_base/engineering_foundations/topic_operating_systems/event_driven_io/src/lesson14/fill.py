"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_ow_data.js. With files: prints them with @@V name@@ (a value, an output or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, statistics as st, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); sys.dont_write_bytecode = True
c = lambda x: f'{x:,}'; esc = lambda s: html.escape(s, quote=False); num = lambda s: float(s.replace(',', ''))
def coll(n):
    "one start of collector.py"
    s = R(n); m = re.match(r'threads ([\d,]+), memory (-?[\d.]+) MB; lines ([\d,]+), longest wait (\d+) ms\n +own memory (-?[\d.]+) MB, kernel stacks (-?[\d.]+) MB, switches ([\d,]+), middle wait ([\d.]+) ms, waited over 100 ms: ([\d,]+)', s)
    return dict(zip('threads mem lines longest own stacks switches middle over'.split(), map(num, m.groups())), first=s.split('\n')[0])
K = {k: [coll(f'{k}_{i}') for i in (1, 2, 3)] for k in ('threads_100_none', 'threads_10000_none', 'loop_100_none', 'loop_10000_none', 'loop_10000_here', 'loop_10000_thread', 'loop_10000_process', 'threads_10000_here')}
assert all(r['lines'] == 5000 for v in K.values() for r in v); mid = lambda k, f: st.median(r[f] for r in K[k])
for k in K:
    if k.endswith('none'): assert all(abs(r[f] - mid(k, f)) <= .5 for r in K[k] for f in ('threads', 'own', 'stacks')) and max(r['longest'] for r in K[k]) <= 1, k
# the opening shows the start whose longest wait is the middle one
show = {k: sorted(K[k], key=lambda r: (r['longest'], r['mem']))[1]['first'] for k in K}
def costrow(n, name, k): return f'<tr><td>{name}</td><td class="n">{c(int(mid(k, "threads")))}</td><td class="n">{abs(mid(k, "own")):.1f} MB</td><td class="n">{abs(mid(k, "stacks")):.1f} MB</td><td class="n">{c(round(mid(k, "switches"), -2).__int__())}</td></tr>'
cost = '\n'.join([costrow(0, '100, a thread for each', 'threads_100_none'), costrow(0, '10,000, a thread for each', 'threads_10000_none'), costrow(0, '10,000, one thread (sections 5 and 6)', 'loop_10000_none')])
def rng(k, f): v = sorted(int(r[f]) for r in K[k]); return c(v[0]) if v[0] == v[-1] else f'{c(v[0])} to {c(v[-1])}'
G = {}   # the GIL: collector_traced.py, two rounds of 12 starts (the expert's and ours), by Python's switch interval; cthread: a helper that gives up the GIL
for k, sw, l, o in re.findall(r'TRACE (\w+) SW=(\S+) .*?longest (\d+) ms, over100 (\d+)', R('gil_first') + '\n' + R('gil')): G.setdefault((k, sw), []).append((int(l), int(o)))
K['loop_10000_thread'] += [dict(longest=l, over=o) for l, o in G[('thread', '.005')]]; assert len(K['loop_10000_thread']) == 27
glong = lambda *k: f'{min(l for l, _ in G[k])} to {max(l for l, _ in G[k])}'
UT = {k: st.median(int(x) for x in re.findall(k + r': middle (\d+) ns', R('uringtime'))) for k in ('pread 0', 'depth 32')}
stop = '\n'.join(f'<tr><td>{n}</td><td class="n">{rng(k, "longest")} ms</td><td class="n">{rng(k, "over")}</td></tr>' for n, k in (('inside the loop', 'loop_10000_here'), ('in a helper thread', 'loop_10000_thread'), ('in a helper process', 'loop_10000_process')))
looks = lambda n: int(re.search(r'@looks: (\d+)', R(n))[1]); NS = (10, 100, 1000, 10000); W = [(n, looks(f'walk_poll_{n}'), looks(f'walk_epoll_{n}')) for n in NS]
assert all(p == 1000 * n and e == n + 1999 and looks(f'register_epoll_{n}') == n for n, p, e in W)
T = {}
for n, p, e in re.findall(r'N (\d+): poll (\d+) ns .*?epoll_wait (\d+) ns', R('cost')): T.setdefault(int(n), []).append((int(p), int(e)))
assert all(len(v) == 3 for v in T.values()); T = {n: [st.median(x) for x in zip(*v)] for n, v in T.items()}
circ = R('in_circles'); assert int(num(re.search(r'([\d,]+) questions', circ)[1])) > 5e6
et = R('epoll_trace').split('\n'); et = et[:4] + [next(l for l in et if 'epoll_wait' in l)]; assert et[4].endswith('= 1')
# the C library's data field has 8 bytes; Python fills the lower 4 with the descriptor, the upper ones hold leftovers
et = [re.sub(r'data=0x(\w+)', lambda m: f'data={int(m[1], 16) & 0xffffffff}', l) for l in et]; assert 'data=4}]' in et[4]
pt = re.sub(r'<([\d.]+)>', lambda m: f'<{float(m[1]):.2f}>', R('poll_trace').split('\n')[0]); assert pt.endswith('= 1 ([{fd=4, revents=POLLIN}]) <1.00>')
at = R('asyncio_trace').split('\n'); q = lambda *k: next(l for l in at if all(x in l for x in k))
def cut(l): return re.sub(r'\) +=', ') =', re.sub(r', \{sa_family.*?\], SOCK_CLOEXEC\)', ', ...)', re.sub(r', 262144, 0, NULL, NULL\)', ', ...)', re.sub(r'data=0x(\w+)', lambda m: f'data={int(m[1], 16) & 0xffffffff}', l))))
atr = [q('epoll_create1')] if any('epoll_create1' in l for l in at) else []
atr += [q('CTL_ADD, 6'), q('epoll_wait', 'data=0x6}]', '-1) = 1'), q('accept4(6, {'), q('CTL_ADD, 7'), q('epoll_wait', 'data=0x7}]'), q('recvfrom', 'step 50')]; atr = [cut(l) for l in atr]
slow = R('slow_line').split('\n'); late = next(l for l in slow if 'job A: step 1' in l).split()[0]; assert next(l for l in slow if 'report' in l).split()[0] == late
steps = [float(l.split()[0]) for l in slow if 'job A' in l]
th = [float(l.split()[0]) for l in R('slow_line_thread').split('\n') if 'job A' in l]; assert th == [.5, 1.0, 1.5, 2.0]
dbg = re.search(r'took ([\d.]+) seconds', R('debug'))[1]
fs = [int(x) for x in re.findall(r'fell asleep (\d+) times', R('coldfile'))]; assert len(fs) == 8 and min(fs) > 24 and "never 'not yet'" in R('file')
ur = re.search(r'(\d+) +io_uring_enter', R('guest_uring'))[1]; assert ur == '512'
V = {'threads none': show['threads_10000_none'], 'loop none': show['loop_10000_none'], 'loop here': show['loop_10000_here'], **{n: esc(R(n)) for n in ('one_by_one', 'a_thread_each', 'not_yet', 'in_circles', 'ask_poll', 'edge', 'loop', 'slow_line')},
     'cost rows': cost, 'stop rows': stop, 'walk rows': '\n'.join(f'<tr><td class="n">{c(n)}</td><td class="n">{c(p)}</td><td class="n">{c(e - n)}</td></tr>' for n, p, e in W),
     'poll 10': f'{T[10][0] / 1000:.1f}', 'epoll 10': f'{T[10][1] / 1000:.2f}', 'poll 10000': f'{round(T[10000][0] / 1000, -1):.0f}', 'epoll 10000': f'{T[10000][1] / 1000:.2f}',
     'poll_trace': esc(pt.replace(', {fd=5', ',\n      {fd=5')), 'epoll_trace': esc('\n'.join(et)), 'asyncio_trace': esc('\n'.join(atr)), 'late': late, 'debug': dbg, 'a_file': esc(R('a_file').split('\n')[-1]), 'gil row': rng('loop_10000_thread', 'longest'), 'gil more': glong('thread', '.005'), 'gil fast': glong('thread', '0.0005'), 'gil slow': glong('thread', '0.02'), 'gil free': glong('cthread', '.005'), 'uring ns': f'{UT["depth 32"]:.0f}', 'pread ns': f'{UT["pread 0"]:.0f}', 'uring calls': ur, 'uring guest': R('guest_uring').split('\n')[0], 'uring box': R('uring')}
if len(sys.argv) > 1:
    for f in sys.argv[1:]: t = open(f).read(); t = re.sub(r'@@FILE ([^@]+)@@', lambda m: esc(open(f'{H}/{m[1]}').read().rstrip()), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], t))
else:
    hero = [dict(mem=mid(k, 'mem'), wait=mid(k, 'longest')) for k in ('threads_10000_none', 'loop_10000_none', 'loop_10000_here')]
    d = dict(hero=hero, own=mid('threads_10000_none', 'own'), stacks=mid('threads_10000_none', 'stacks'), time=[[n, *T[n]] for n in NS], steps=steps, stop=[[int(r['longest']) for r in K[k][:3]] for k in ('loop_10000_here', 'loop_10000_thread', 'loop_10000_process')])
    open(H + '/../parts/40_js_ow_data.js', 'w').write('// written by src/lesson14/fill.py from the recorded runs; do not edit by hand\nwindow.OWD=' + json.dumps(d, separators=(',', ':')) + ';\n')
    if 'show' in os.environ: print('\n'.join(f'--{k}\n{v}' for k, v in V.items()))
