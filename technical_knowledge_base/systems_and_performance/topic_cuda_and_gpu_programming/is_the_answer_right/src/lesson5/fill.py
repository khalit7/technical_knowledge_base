"""Puts the recorded runs (out/) into the page. Without arguments: writes ../parts/50_js_ir_data.js. With files: prints them with
@@OUT name@@ (real output, as text), @@V name@@ (a value or table rows) and @@FILE name@@ (a piece of a program of this folder) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip()
def runs(t): return {m[1]: m[2].rstrip() for m in re.finditer(r'== (.+)\n([\s\S]*?)exit code \d+\n?', t + '\n')}
S, R, T1, T2 = (runs(read(f'out/{n}.txt')) for n in ('small', 'race', 'tools1', 'tools2')); PR = [runs(read(f'out/price{k}.txt')) for k in (1, 2, 3)]; D = runs(read('out/digits.txt'))
PT = runs(read('out/printed.txt')) if os.path.exists(H + '/out/printed.txt') else {}      # the page's own listings, run by run.sh printed (needs the built page: build, run, build again)
if not PT: print('out/printed.txt is missing: run run.sh printed, then build again', file=sys.stderr)
CS = 'compute-sanitizer --print-limit 1 '
# ---- tool outputs, without the lines about the processor's side and the count of unprinted reports
def tool(t): return '\n'.join(l for l in t.split('\n') if not re.search(r'Saved host backtrace|Host Frame|were not printed|Target application|^========= $|/lib|libc', l))
rc = T2[CS + '--tool racecheck ./race 1 256 2 1']; assert 'all zeros: 0 | right 1 of 1' in rc and '[512 hazards]' in rc
ini = tool(T2[CS + '--tool initcheck ./unwritten 0'])
rcl = rc.split('\n')
OUT = {'puzzle': '$ nvcc -arch=sm_120 -lineinfo past.cu -o past\n$ ./past\n' + S['./past'], './three': S['./three'], './t1': PT.get('./t1', 'NOT RUN'), './must': PT.get('./must', 'NOT RUN'),
       'mem plain': '$ compute-sanitizer ./past\n' + T1[CS + './past'], 'mem padding': '$ compute-sanitizer --padding 64 ./past\n' + tool(T1[CS + '--padding 64 ./past']),
       'racecheck': '$ compute-sanitizer --tool racecheck ./race 1 256 2 1\n' + '\n'.join(rcl[1:3] + ['...'] + [l for l in rcl if l.startswith('no barrier') or 'SUMMARY' in l]),
       'initcheck': '$ compute-sanitizer --tool initcheck --print-limit 1 ./unwritten 0\n' + ini}
assert '0 errors' in OUT['mem plain'] and 'past.cu:12' in OUT['mem padding'] and '2 errors' in OUT['mem padding'] and 'race.cu:26' in OUT['racecheck'] and 'race.cu:28' in OUT['racecheck'] and '1024 errors' in OUT['initcheck']
assert '<= n' in read('past.cu').split('\n')[11]
# ---- pieces of programs
rl = read('race.cu').split('\n'); assert 's[t] = ' in rl[25] and 's[t + half]' in rl[27]
cw = read('relu.cu'); cw = cw[cw.index('bool close_enough'):]; cw = cw[:cw.index('\n}\n') + 2]; assert cw in read('routine.cu')
te = read('test.cu'); te = te[te.index('#include'):]
ro = read('routine.cu'); ro = ro[ro.index('int main() {'):]
co = read('colleague.cu'); co = co[co.index('__global__ void add_all'):]; co = co[:co.index('\n}\n') + 2]
FILES = {'race lines': '\n'.join(f'{k:2}  {rl[k - 1]}' for k in range(24, 32)), 'close_enough': cw, 'test': te, 'routine': ro, 'colleague': co}
# ---- values
V = {}
def short(t, *keep): return '\n'.join(re.sub(r'(square|sum_no_barrier)\([^)]*\)\+0x\w+ ', r'\1(...) ', re.sub(r' at 0x\w+', ' ...', re.sub(r'^=+ ', '', l))) for l in t.split('\n') if any(k in l for k in keep))
V['mem short'] = short(OUT['mem padding'], 'Invalid', ' at square', 'by thread', 'nearest allocation', 'SUMMARY')
V['race short'] = short(rc, 'Race reported', '0x160')
V['init short'] = short(OUT['initcheck'], 'Uninitialized', ' at square', 'by thread', 'SUMMARY')
assert '200 of 200 launches, one lost number seen in 200 of 200' in S['./whole'] and 'n 128: right 20 of 20' in S['./whole'] and 'n 129: right 0' in S['./whole'] and 'n 256: right 0' in S['./whole']
assert S['./relu'].count(': wrong\n') == 8 and all(f'got {g}, wanted -inf: wrong' in S['./relu'] for g in ('5', '0', 'inf', '-1e+09')) and 'got nan, wanted nan: right' in S['./relu'] and 'got -inf, wanted -inf: right' in S['./relu']
E = S['python emb.py']; assert '512 rows into 43 | gradient of the embedding table: 1 answers' in E and '131072 rows into 43 | gradient of the embedding table: 20 answers' in E
assert '0 errors' in T2[CS + '--tool synccheck ./unwritten 4'] and '128 errors' in T2[CS + '--tool synccheck ./unwritten 5']
o = S['./old_answer'].split('\n'); V['old 1'], V['old 2'] = o[0].replace('test 1: ', ''), o[1].replace('test 2: ', '')
d = re.search(r'64-bit loop ([\d.]+) \| 32-bit loop ([\d.]+) \| kernel ([\d.]+)', D['./digits 1000 10000']); f6 = lambda x: f'{float(x):,.6f}'
to = re.search(r'n 1000 \| PyTorch, card ([\d.]+)', D['python reference.py 1000 1000000'])[1]
V['s ref'], V['s loop'], V['s ours'], V['s torch'], V['s diff'] = f6(d[1]), f6(d[2]), f6(d[3]), f6(to), f'{abs(float(d[3]) - float(d[1])):.6f}'
round_ = {int(k.split()[1]): float(re.search(r'kernel: largest relative difference ([\d.e-]+)', v)[1]) for k, v in D.items() if k.startswith('./digits')}
V['round 1000'] = f'{round_[1000]:.1e}'
for k, v in R.items():
    w, n, c, times = k.split()[1:]
    if times == '20': V[f'r {w} {n} {c}'] = re.search(r'right (\d+) of', v)[1]
seq = lambda k: R[k].split(': ')[1].split(' |')[0].split()
def wrap(q): return '\n'.join(' '.join(q[i:i + 10]) for i in range(0, 20, 10))
same, other = seq('./race 1 256 0 20'), seq('./race 1 256 1 20'); V['seq same'], V['seq other'] = wrap(same), wrap(other)
assert V['r 0 256 0'] == '20' and V['r 0 512 0'] == V['r 1 256 1'] == '0' and V['r 1 256 0'] == '13' and 'right 993' in R['./race 1 256 0 1000'] and 'right 0 of 1000' in R['./race 1 256 1 1000'] and 'right 1000' in R['./race 2 256 1 1000'] and 'both equal' in read('out/leftovers.txt')
V['fma'] = f"{int(S['./fma'].split()[0]):,}"
mid = lambda k, w: sorted(float(re.search(w + r' ([\d.]+) us', p[k])[1]) for p in PR)[1]; n0 = lambda x: f'{x:,.0f}'
def two(x): e = 10 ** (len(str(int(x))) - (3 if x > 1e5 and x < 2e5 and 0 else 2)); return f'{round(x / e) * e:,}'
sq, su = mid('./price', 'square'), mid('./price', 'sum'); k = [q for q in PR[0] if q.startswith('compute-sanitizer --padding')][0]; r = [q for q in PR[0] if 'racecheck' in q][0]; i_ = [q for q in PR[0] if 'initcheck' in q][0]
V.update({'p sq': f'{sq:.1f}', 'p sum': f'{su:.1f}', 'p sq mem': n0(mid(k, 'square')), 'p sum mem': n0(mid(k, 'sum')), 'p sq x': n0(mid(k, 'square') / sq), 'p sum x': n0(mid(k, 'sum') / su), 'p sq raceus': two(mid(r, 'square')), 'p sq race': two(mid(r, 'square') / sq), 'p sum race': two(mid(r, 'sum') / su), 'p sq init': n0(mid(i_, 'square')), 'p sum init': n0(mid(i_, 'sum'))})
Q = [read(f'out/same{k}.txt') for k in (1, 2, 3)]
def rnd(x): return ''.join(f'<td class="n">{v.strip()}</td>' for v in x.strip('[]').split(','))
z = re.findall(r'randn, seed 0 \| (\w+) \| (\[.*?\])', Q[0]); V['randn cpu'], V['randn cuda'], V['randn cuda2'] = (rnd(x[1]) for x in z)
def ops(mode):
    t = {}
    for q in Q:
        for m in re.finditer(r'20 times \| ' + mode + r' \| (.+?) \| different answers (\d+) .*\| ([\d.]+) us', q): t.setdefault(m[1], []).append((int(m[2]), float(m[3])))
    return {a: (b[0][0], sorted(x[1] for x in b)[1]) for a, b in t.items()}
A, B = ops('default'), ops('deterministic'); us = lambda x: f'{x:,.0f} µs' if x >= 100 else f'{x:.1f} µs'
name = lambda a: '<code>' + a.split(',')[0].split(' (')[0] + '</code>'
V['same rows'] = '\n'.join(f'<tr{" class=on" if v[0] > 1 else ""}><td>{name(a)}</td><td class="n">{v[0]}</td><td class="n">{us(v[1])}</td><td class="n">{B[a][0]}</td><td class="n">{us(B[a][1])}</td></tr>' for a, v in A.items())
ix = [a for a in A if a.startswith('index_add')][0]; V['idx x'] = f'{B[ix][1] / A[ix][1]:.1f}'
hu = S['./huge']; V['huge'] = f"{float(re.search(r'largest ([\d.e-]+)', hu)[1]):.6f}"; assert hu.count('input ') == 6 and 'missing 1.7e-06' in hu
# ---- the listings as printed, and their broken variants (printed.py)
if PT:
    w1 = lambda k: int(re.search(r'wrong: (\d+) of 1000', PT[k])[1]); wr = lambda k: dict((int(a), int(b)) for a, b in re.findall(r'n = (\d+): (\d+) wrong', PT[k])); N = (0, 1, 255, 256, 257, 512, 1000, 100000)
    assert w1('./t1') == w1('./t1_past') == w1('./t1_no_if') == w1('./t3') == 0 and w1('./t1_nothing') == 1000 and w1('./t1_double') == w1('./t3_double') and w1('./t1_down') == 232 and 'cudaGetLastError(): invalid argument' in PT['./t1_1024'] and PT['./t4'].count('wrong: 0 of 1000') == 20
    assert not any(wr('./r').values()) and [n for n in N if wr('./r_past')[n]] == [1, 255, 257, 1000, 100000] and set(wr('./r_past').values()) == {0, 20} and all(any(wr(k).values()) for k in ('./r_no_if', './r_down', './r_double', './r_skip0'))
    assert not any(wr('./s').values()) and not any(wr('./s_nan').values()) and not any(wr('./s_bad_no_barrier')[n] for n in N if n > 2)
    assert 'thread [128,0,0]'.replace(' [', ': [') in PT['./must'] and 'Assertion' in PT['./must_instead'] and 'wrong squares: 0 of 384' in PT['./must_right'] and 'is now 0.25' in PT['./must_right']
    V['say'] = PT['./say'].split('\n')[0]; V['wrong double'] = str(w1('./t1_double'))
    SR = {'right': 's', 'barrier missing': 's_no_barrier', 'ordinary addition': 's_race', 'thread blocks rounded down': 's_down', '<code>i &lt; n</code> missing': 's_no_if', '<code>i &lt;= n</code>': 's_past', 'total not set to 0': 's_no_reset', 'adds nothing': 's_nothing'}
    V['sum rows'] = '\n'.join(f'<tr{" class=on" if k == "right" else ""}><td>{k}</td>' + ''.join(f'<td class="n">{wr("./" + v)[n]}</td>' for n in N[1:]) + '</tr>' for k, v in SR.items())
else: V.update({'say': 'NOT RUN', 'wrong double': 'NOT RUN', 'sum rows': ''})
c = S['./colleague'].split('\n'); V['colleague'], V['repaired'] = c[0].replace('colleague: ', ''), c[1].replace('repaired: ', '')
# ---- table of sizes
rows = []
for l in S['./sizes'].split('\n'):
    n = int(l.split()[1]); g = {}
    for nm in ('right', 'rounds down', 'no if', 'race'):
        q = re.search(r'\| ' + nm + r' [\d.]+ \(([^)]+)\)', l)[1]; g[nm] = 'refused' if 'invalid' in q else 'ok' if float(q) <= 1e-5 else 'wrong'
    rows.append([n, *g.values()])
MX = {'a write past the end': './past', 'race of two thread blocks': './race 0 512 0 1', 'no barrier': './race 1 256 0 1', 'x never filled': './unwritten 0', 'kernel writes nothing': './unwritten 1', 'address 0': './launches'}
def hit(a, t): return not re.search(r'SUMMARY: 0 (errors|hazards)', T1.get(f'{CS}{t} {a}') or T2[f'{CS}{t} {a}'])
matrix = [[m, hit(a, '--padding 64'), hit(a, '--tool racecheck'), hit(a, '--tool initcheck')] for m, a in MX.items()]
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read()
        for tag, d_, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): t = re.sub('@@' + tag + r' ([^@]+)@@', lambda k: html.escape(d_[k[1]], quote=False) if esc else d_[k[1]], t)
        sys.stdout.write(t)
else:
    data = dict(rounding=round_, sizes=rows[:-1], same=[int(x) / 256 for x in same], other=[int(x) / (256 * (k + 1)) for k, x in enumerate(other)], matrix=matrix, ops=[[name(a)[6:-7], v[0], B[a][0]] for a, v in A.items()])
    open(H + '/../parts/50_js_ir_data.js', 'w').write('// written by src/lesson5/fill.py from the recorded runs; do not edit by hand\nwindow.IRD=' + json.dumps(data, separators=(',', ':')) + ';\n')
    if '-v' in os.environ.get('IR', ''): print(json.dumps(data, indent=0)); print({k: v for k, v in V.items()})
