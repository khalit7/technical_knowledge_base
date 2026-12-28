"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_ag_data.js. With files: prints them with @@OUT name@@ (real output, as text),
@@V name@@ (one value), @@FILE name@@ (a program of this folder) and @@KERNEL file:name@@ (one function of a program, with the comment line above it) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip()
parts = lambda n: {m[1]: m[2].rstrip() for m in re.finditer(r'== (.+)\n([\s\S]*?)(?=\n== |\Z)', read(n))}
P, Q, HG = parts('out/puzzle.txt'), parts('out/probe.txt'), parts('out/hang.txt')
mid = lambda f, w: sorted(float(x) for x in re.findall(r'time \| ' + re.escape(w) + r' +\| +([\d.]+)', read(f)))
def med(f, w): v = mid(f, w); assert len(v) == 3, (w, v); return v[1]
n0 = lambda x: f'{round(x):,}'; n1 = lambda x: f'{x:.1f}'
starts = [float(x) for x in re.findall(r'sum ([\d.]+)', P['mean_race'])]; RIGHT = 2883582.25; N = 1048576
assert len(starts) == 5 == len(set(starts)) and P['mean_atomic'].count('sum 2883582.25,') == 5 == P['mean_right'].count('sum 2883582.25,')
T, A = 'out/times.txt', 'out/adv.txt'
t = {k: med(T, w) for k, w in {'atomic': 'one atomic addition per loss', 'halving': 'halving, one per thread block', 'empty': 'empty kernel, 4,096 thread blocks', 'p1': '1 places', 'p2': '2 places', 'p8': '8 places', 'own': '1048576 places', 'big': '134,217,728 losses, halving', 'big atomic': '134,217,728 losses, atomic', 'big 64': '134,217,728 losses, halving, 64 places'}.items()}
t['torch'] = sorted(float(x) for x in re.findall(r'losses \| ([\d.]+)', read('out/torch.txt')))[1]
a = {k: med(A, w) for k, w in {'one': 'thread 0 adds all 256, 1048576 losses', 'one big': 'thread 0 adds all 256, 134217728 losses', 'smem': 'atomic additions in shared memory, 1048576 losses', 'smem big': 'atomic additions in shared memory, 134217728 losses', 'count': 'counts of 43 characters'}.items()}
nob = [int(x) for x in re.findall(r'no barrier (\d+), with barrier 0, one warp without barrier 0', Q['4'])]; assert len(nob) == 5
fw = [(int(b), int(th), float(x), float(y), float(g)) for b, th, x, y, g in re.findall(r'block (\d+) thread (\d+): ([\d.]+) \+ ([\d.]+), got ([\d.]+)', Q['4'])]; first = fw[1]
assert Q['5'].count('one barrier 4096, a barrier in every round 0') == 5
ow = [int(x) for x in re.findall(r'no barrier (\d+)$', Q['5'], re.M)]; half = [int(x) for x in re.findall(r'only the lower half waits: wrong (\d+)', Q['7'])]; assert Q['7'].count('wrong sums 0 of 4096') == 5
R6 = [(int(m[1]), int(m[2]), m[3], m[4].split(), int(m[5])) for m in re.finditer(r'(\d+) losses, +(\d+) thread blocks, right ([\d.]+): ([\d. ]+?) +right: (\d+) of 10', Q['6'])]; assert len(R6) == 5
f2 = lambda x: f'{x:,.2f}'
def rng(v): u = sorted(set(v), key=float); return f2(float(u[0])) if len(u) == 1 else f'{f2(float(u[0]))} to {f2(float(u[-1]))}'
assert HG['arms 1'] == 'launched 1 thread blocks\nexit code 124' and 'wrong: 0 of 1048576' in HG['cured 4096'] and HG['chain 1021'] == 'launched 1021 thread blocks\nexit code 124' and 'finished' in HG['chain 1020']
assert all(HG[k].count('wrong: 0 of 262144\nfinished\nexit code 0') == 5 for k in ('quarter 4096', 'fourth 4096'))
V = {'race1': f2(starts[0]), 't atomic': n0(t['atomic']), 't halving': n1(t['halving']), 't empty': n1(t['empty']), 't p1': n0(t['p1']), 't p2': n0(t['p2']), 't p8': n0(t['p8']), 't own': n1(t['own']), 't big': n0(t['big']), 't big atomic': n0(t['big atomic']), 't torch': n0(t['torch']),
     'one': n1(a['one']), 'one big': n0(a['one big']), 'smem': n0(a['smem']), 'smem big': n0(a['smem big']), 'count': n0(a['count']), 'nob lo': n0(min(nob)), 'nob hi': n0(max(nob)), 'one warp lo': n0(min(ow)), 'one warp hi': n0(max(ow)), 'half lo': n0(min(half)), 'half hi': n0(max(half)),
     'fw got': f'{first[4]:g}', 'fw x': f'{first[2]:g}', 'fw y': f'{first[3]:g}', 'fw left': f'{first[4] - first[2]:g}',
     'race rows': ''.join(f'<tr{" class=on" if n == 512 else ""}><td class="n">{n:,}</td><td class="n">{b:,}</td><td class="n">{f2(float(r))}</td><td>{rng(v)}</td><td>{ok} of 10</td></tr>' for n, b, r, v, ok in R6)}
BS = sorted(float(x) for x in re.findall(r'losses, halving \| ([\d.]+)', read(T))); assert len(BS) == 3; V['big lo'], V['big hi'], V['t big 64'] = n0(BS[0]), n0(BS[2]), n0(t['big 64'])
kept = sorted(int(x) for x in re.findall(r'together (\d+) of 1048576', read(A))); V['kept lo'], V['kept hi'] = n0(kept[0]), n0(kept[2])
assert len(kept) == 3 == read(A).count('atomicAdd: wrong 0') == read(A).count('found 45590, right 45590') == read(A).count('every one once: yes') == read(A).count('largest loss: 6.125, right 6.125') == read(A).count('losses above 5 in block 0: 22; wrong blocks 0')
O = read('out/order.txt').split('\n'); assert O[0].count(' 705.25') == 10 and O[1].count(' 1406.25') == 11
T2, SP = read('out/times2.txt'), parts('out/splits.txt'); m2 = lambda w: med('out/times2.txt', w)
assert T2.count('| 11534329 | right 11534329') == 3 and T2.count('wrong sums 0') == 12 and len(re.findall('wrong sums', T2)) == 12
V |= {'t int': n0(m2('int, one place')), 'own h': n1(m2('1048576 losses, own place, halving')), 'own 1': n1(m2('1048576 losses, own place, thread 0 adds')), 'own h big': n0(m2('134217728 losses, own place, halving')), 'own 1 big': n0(m2('134217728 losses, own place, thread 0 adds')), 'only big': n0(m2('134217728 losses, only the atomic additions')), 't p256': n0(med(T, '256 places')), 'halving lo': n1(mid(T, 'halving, one per thread block')[0]), 'halving hi': n1(mid(T, 'halving, one per thread block')[2])}
assert SP['neighbours 1'] == 'launched, \nexit code 124' == SP['later'] and SP['warps 4096'].count('wrong 0 of 1048576') == 5 == SP['halves 4096'].count('wrong 0 of 1048576')
past = [int(x) for x in re.findall(r'busy for 1000000 cycles: thread 0 is past its barrier after (\d+), 128 of 128', SP['finished'])]; assert len(past) == 3 and SP['finished'].count('128 of 128') == 9; V['past'] = n0(sorted(past)[1])
V['warp right'] = f"{float(re.search(r'right ([0-9.]+)', SP['race'])[1]):g}"; r1, r2 = re.findall(r'right [\d.]+: ([\d. ]+) \(the first loss is ([\d.]+)\)', SP['race']); V['warp one'] = ' '.join(sorted(set(r1[0].split()))); V['warp first'] = r1[1]; u = sorted(float(x) for x in r2[0].split()); V['per1 lo'], V['per1 hi'] = n0(u[0]), n0(u[-1])
CN = {k: float(re.search(r'inst_executed\.sum +inst +([\d,]+)', v)[1].replace(',', '')) / 4096 for k, v in parts('out/counts.txt').items()}; V['inst h'], V['inst 1'] = n0(CN['halving']), n0(CN['one'])
MK = read('out/marks.txt'); assert MK.count('neighbours: after 1 s: still running; marks: 0 to 255: 1;') == 3 and 'halves: after 1 s: ended' in MK   # section 7 tells these
V['times faster'] = n0(t['atomic'] / t['halving'])
assert first[:2] == (1, 0) and first[2:4] == (5.25, 5.0)                                        # section 4 tells this one
OUT = {'puzzle': '$ nvcc -arch=sm_120 mean_race.cu -o mean_race\n' + '\n'.join('$ ./mean_race\n' + l for l in P['mean_race'].split('\n')),
       'atomic': '\n'.join('$ ./mean_race\n' + l for l in P['mean_atomic'].split('\n')[:2]), 'right': '$ nvcc -arch=sm_120 mean_right.cu -o mean_right\n$ ./mean_right\n' + P['mean_right'].split('\n')[0],
       'look': Q['3'], 'arms': '$ nvcc -arch=sm_120 hang.cu -o hang\n$ timeout 5 ./hang arms 1\nlaunched 1 thread blocks', 'cured': '$ timeout 5 ./hang cured 4096\n' + HG['cured 4096'].replace('\nexit code 0', ''),
       'chain': '$ timeout 5 ./hang chain 1020\n' + HG['chain 1020'].replace('\nexit code 0', '') + '\n$ timeout 5 ./hang chain 1021\nlaunched 1021 thread blocks', 'index': read('out/torch_index.txt')}
FILES = {n: read(n) for n in ('mean_race.cu', 'mean_right.cu', 'hang.cu', 'torch_index.py', 'probe.cu', 'adv.cu')}
def kernel(q):
    f, k = q.split(':'); s = FILES[f]; m = re.search(r'(?:^//[^\n]*\n)?^__global__ void ' + k + r'\([\s\S]*?^\}', s, re.M); assert m, q
    return re.sub(r'^// (?:WRONG|forbidden|the same|one warp|----)[^\n]*\n', '', m[0]) if k in ('sum_and_difference_cured', 'wait_for_next', 'look', 'count_characters', 'collect', 'largest') else m[0]
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read(); e = lambda x: html.escape(x, quote=False)
        s = re.sub(r'@@OUT ([^@]+)@@', lambda k: e(OUT[k[1]]), s); s = re.sub(r'@@FILE ([^@]+)@@', lambda k: e(FILES[k[1]]), s)
        s = re.sub(r'@@KERNEL ([^@]+)@@', lambda k: e(kernel(k[1])), s); s = re.sub(r'@@V ([^@]+)@@', lambda k: V[k[1]], s); sys.stdout.write(s)
else:
    data = dict(starts=starts, right=RIGHT, n=N, t={k: round(v, 2) for k, v in t.items()})
    open(H + '/../parts/50_js_ag_data.js', 'w').write('// written by src/lesson4/fill.py from the recorded runs; do not edit by hand\nwindow.AGD=' + json.dumps(data, separators=(',', ':')) + ';\n')
