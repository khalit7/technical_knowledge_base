"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_cm_data.js. With files: prints them with @@OUT name@@ (real output), @@V name@@ (one value), @@FILE name@@ (a program or a piece of it),
@@ROWS name@@ (rows of a table) and @@TIME@@ filled in. Times on the page: the middle one of the three program starts."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip(); READING = '31 min, plus 8 in closed asides'
n0 = lambda x: f'{round(x):,}'
def starts(name):
    r = {}
    for l in read(f'out/{name}.txt').split('\n'):
        p = l.split(' | ')
        if len(p) >= 3: assert float(p[-1]) == 0, l; r.setdefault(p[0], []).append([float(x) for x in p[1:-1]])
    assert all(len(v) == 3 for v in r.values()), name; return {k: [sorted(c)[1] for c in zip(*v)] for k, v in r.items()}
# ---- the puzzle: the start in the middle, by kernel two
raw = [s.strip() for s in re.split(r'start \d\n', read('out/two_lines.txt'))[1:]]; P = [[int(x) for x in re.findall(r': +(\d+) us', s)] for s in raw]; k = sorted(range(3), key=lambda j: P[j][1])[1]; one, two = P[k]
U = 121e12 / 2 / 64; lim2 = 67108864 * 48 / U * 1e6; assert round(lim2) == 3408
T, F, ST, CB = starts('times'), starts('times_fast'), starts('in_text_steps'), starts('combined')
def sass(prog, fn): return [l[6:].strip() for l in re.search(r'Function : _Z\d+' + fn + r'P\S*\n([\s\S]*?)(?=\nFunction|\Z)', read(f'out/{prog}.sass.txt'))[1].split('\n')]
real = lambda ls: [l for l in ls if l != 'NOP']; upto = lambda ls: ls[:max(i for i, l in enumerate(ls) if re.match('EXIT|RET', l)) + 1]      # behind the last EXIT or RET only an endless jump and empty places
sq = sass('square_checked', 'square'); sq17 = sq[:max(i for i, l in enumerate(sq) if l == 'EXIT') + 1]; assert len(sq17) == 17
five = [next(l for l in sq17 if l.startswith(a)) for a in ('IMAD.WIDE R2', 'LDG', 'FMUL', 'STG')]
f1 = [l for l in sass('two_lines', 'one') if l.startswith('FFMA')]; f2 = [l for l in sass('two_lines', 'two') if re.match('F2F|DFMA', l)]; assert len(f1) == 16 and len(f2) == 48
pl, pr = sass('same_place', 'plain'), sass('same_place', 'promise'); cnt = lambda ls, a: sum(l.startswith(a) for l in ls); assert [cnt(pl, 'LDG'), cnt(pl, 'STG'), cnt(pr, 'LDG'), cnt(pr, 'STG'), cnt(pr, 'FFMA')] == [2, 2, 1, 1, 1]
C = read('out/counts.txt'); val = lambda head, m: int(re.search(re.escape(head) + r'[\s\S]*?' + m + r'\.sum +inst +([\d,]+)', C)[1].replace(',', ''))
assert val('== two', 'pipe_fp64') == 48 * 2097152 and val('== one', 'pipe_fp64') == 0
stg = {a: val(f'{a}(const', 'op_global_st') / 65536 for a in ('row_sum', 'row_sum_promise', 'row_sum_own')}; assert list(stg.values()) == [65, 2, 1]
fl = {a: b.strip().split('\n') for a, b in re.findall(r'== (\w+)\n([\s\S]*?)(?=\n==|\Z)', read('out/flags.txt'))}; ans = lambda b, q: next(l for l in fl[b] if l.startswith(q)).split(' = ')[1]
assert ans('flags', '5 / 3') == '1.66666663' and ans('flags_fast', '5 / 3') == '1.66666675' and ans('flags_fast', '9.99995e-41') == '0'
DE = read('out/divide_error.txt').split('\n'); assert 'best float 100.0 %' in DE[0] and 'best float 70.4 %' in DE[1] and 'two away 0.08 % | more 0' in DE[1]
SC = read('out/steps_code.txt'); assert 'in the text: 500 FFMA' in SC
W = read('out/which.txt'); assert 'inside b_two: b_two.1.sm_90.cubin b_two.2.sm_120.cubin' in W and W.count('2.5 squared: 6.25\nwrong: 0 of 1000') == 2; assert W.count('unsupported toolchain') == 3 and W.count('no kernel image') == 1 and '2.5 squared: 6.25\nwrong: 0 of 1000' in W
J = {l.split(' | ')[0]: float(l.split(' | ')[2].split()[0]) for l in read('out/ptx_text.txt').split('\n')}
JE, JA = [sorted(J[f'version 9.1, {w} {k}'] for k in (1, 2, 3)) for w in ('empty store', 'again')]; assert JE[2] - JE[0] < 1
cub = lambda f, name: re.search(r'__global__ void ' + name + r'\([\s\S]*?\n\}', read(f))[0]
src = read('two_lines.cu'); ptx = read('out/square_checked.ptx').replace('\t', '    '); ptx = re.search(r'    ld\.param[\s\S]*?ret;', ptx)[0]; ptx = '\n'.join(re.sub(r'^    (\S+) +', lambda m: '    ' + m[1] + ' ', l) for l in ptx.split('\n')); assert ptx.count(';') == 18, ptx.count(';')
sp, st = ST['input'], ST['in the text']; c = {k: CB[f'{a}, blocks of {b}'][0] for k, a, b in (('c0', 'half_sum', 32), ('c1', 'with_f', 32), ('c2', 'with_s', 32), ('c3', 'with_f_and_s', 32), ('d0', 'half_sum', 256), ('d1', 'with_f', 256), ('d2', 'with_s', 256), ('d3', 'with_f_and_s', 256))}
OUT = {'lines': '$ nvcc -arch=sm_120 two_lines.cu -o two_lines\n$ ./two_lines\n' + raw[k], 'place': '$ nvcc -arch=sm_120 same_place.cu -o same_place\n$ ./same_place\n' + read('out/same_place.txt'), 'in_text': '$ python in_text.py\n' + read('out/in_text.txt')}
FILES = {'two_lines.cu': src, 'same_place.cu': read('same_place.cu'), 'in_text.py': read('in_text.py'), 'ptx': ptx, 'sass five': '\n'.join(l + ' ;' for l in five), 'half_sum': cub('combined.cu', 'half_sum'),
    'steps': '// kernel one\n' + '\n'.join(l + ' ;' for l in f1[1:3]) + '\n\n// kernel two\n' + '\n'.join(l + ' ;' for l in f2[:6])}
for a in ('v = v * 0.99f + 0.01f;', 'v = v * 0.99 + 0.01;'): assert a in src
for a in ('y[r] = 0;\n  for (int c = 0; c < cols; c++) y[r] += x[r * cols + c];', 'float s = 0;\n  for (int c = 0; c < cols; c++) s += x[r * cols + c];\n  y[r] = s;'): assert a in read('times.cu')
V = {'one': n0(one), 'two': n0(two), 'td': n0(two - one), 'two share': n0(100 * lim2 / two), 'csq': n0(val('== square', 'smsp__inst_executed')), 'own share': n0(100 * 316 / T['row_sum_own'][0]), 'sum': n0(T['row_sum'][0]), 'own': n0(T['row_sum_own'][0]),
     'jit1': n0(JE[1]), 'jit2': f"{JA[1]:.2f}", 'i1': n0(val('== one', 'smsp__inst_executed') / 2097152), 'i2': n0(val('== two', 'smsp__inst_executed') / 2097152), 'warn': read('out/warnings.txt'), 'ilist': n0(round(val('== two', 'smsp__inst_executed') / (170 * 4 * 2950e6) * 1e6, -1)), 'wdram': n0(float(re.search(r'row_sum\(const[\s\S]*?bytes_op_write\.sum +Mbyte +([\d.]+)', C)[1])), 'archs': '7.5, 8.0, 8.6, 9.0, 10.0 and 12.0', 'ssave': n0(round(sp[2]) - round(st[2])), 'scomp': n0(st[0]), 'spay': n0(round(round(st[0]) * 1000 / (round(sp[2]) - round(st[2])), -1)),
     'idiv': str(len(real(upto(sass('flags', 'divide'))))), 'ifast': str(len(real(upto(sass('flags_fast', 'divide'))))), 'div': n0(T['many_divisions'][0]), 'divf': n0(F['many_divisions'][0]), 'divr': f"{T['many_divisions'][0] / F['many_divisions'][0]:.1f}",
     'fma1': '0.0000000149', 'fma0': ans('flags_nofmad', '0.1 * 10'), 'c0s': n0(100 * 316 / c['c0']), **{q: n0(v) for q, v in c.items()}}
assert ans('flags', '0.1 * 10') == '1.49011612e-08' and V['fma0'] == '0' and V['csq'] == '544' and V['i1'] == '33' and V['i2'] == '253' and V['warn'] == '80' and V['idiv'] == '130' and V['ifast'] == '15'
tr = lambda cells, on=0: f'<tr{" class=on" if on else ""}>' + ''.join(cells) + '</tr>'; n = lambda v: f'<td class="n">{v}</td>'; t = lambda v: f'<td>{v}</td>'
ROWS = {'rows': '\n'.join(tr([t(b), n(int(stg[a])), n(n0(T[a][0]))]) for a, b in (('row_sum', '<code>y[r] += ...</code>'), ('row_sum_promise', 'the same, with <code>__restrict__</code>'), ('row_sum_own', 'own variable <code>s</code>'))),
    'steps': tr([t('1. an input'), n(n0(sp[0])), n(n0(sp[1])), n(n0(sp[2]))]) + '\n' + tr([t('2. in the text'), n(n0(st[0])), n(n0(st[1])), n(n0(st[2]))]),
    'comb': '\n'.join(tr([t(b), n(n0(c['c' + a])), n(n0(c['d' + a]))], a == '3') for a, b in (('0', 'as it is'), ('1', 'only <code>0.5f</code>'), ('2', 'only the own variable <code>s</code>'), ('3', 'both')))}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read().replace('@@TIME@@', READING)
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0), ('ROWS', ROWS, 0)): s = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: html.escape(d[m[1]], quote=False) if esc else d[m[1]], s)
        sys.stdout.write(s)
else:
    open(H + '/../parts/50_js_cm_data.js', 'w').write('// written by src/lesson11/fill.py from the recorded runs; do not edit by hand\nwindow.CMD=' + json.dumps(dict(one=one, two=two), separators=(',', ':')) + ';\n'); print({k: V[k] for k in V})
