"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_so_data.js. With files: prints them with @@OUT name@@ (real output), @@V name@@ (one value), @@FILE name@@ (a program or a piece of it),
@@ROWS name@@ (rows of a table) and @@TIME@@ filled in. Times on the page: the middle one of the three program starts."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); OUTS = os.environ.get('SO_OUT', H + '/out'); read = lambda n: open(OUTS + n[3:] if n.startswith('out/') else f'{H}/{n}').read().rstrip(); READING = '33 min, plus 14 in closed asides'
n0 = lambda x: f'{round(x):,}'; mid = lambda v: sorted(v)[1]
def starts(name, checked=True):
    r = {}
    for l in read(f'out/{name}.txt').split('\n'):
        p = l.split(' | ')
        if l.startswith('#') or len(p) < 2: continue
        k, v = (p[-3], p[-2]) if checked else (p[0], p[1])
        if checked: assert p[-1] == '0', l
        r.setdefault(k, []).append(float(v))
    assert r and all(len(v) == 3 for v in r.values()), name; return {k: mid(v) for k, v in r.items()}
def middle(name, pat):
    """of three starts the whole output of the one in the middle"""
    S = [s.strip() for s in re.split(r'# start \d\n', read(f'out/{name}.txt'))[1:]]; assert len(S) == 3; t = [int(re.search(pat, s)[1].replace(',', '')) for s in S]; k = sorted(range(3), key=lambda j: t[j])[1]; return S[k], t[k]
F, first = middle('softmax_first', r'(\d+) us'); G, ours = middle('softmax', r'(\d+) us'); SU, _ = middle('sum', r' 32768 thread blocks: sum \d+, (\d+) us')
assert ' nan ' in F and ' 1.0000 ' in G and '1 of 2097152' in F and ': 0 of 2097152' in G and 'sum 369098752' in SU
ALLS = [int(x) for x in re.findall(r'sum (\d+),', read('out/sum.txt'))]; SPR = [(int(a), int(b), float(c)) for a, b, c in re.findall(r'(\d+) losses, (\d+) blocks: largest difference (\S+) of', read('out/sum_spread.txt'))]; assert len(SPR) == 12 and all(c == 0 for a, b, c in SPR if a == 1048576) and max(c for a, b, c in SPR) < 3690 and max(abs(x - 369098750) for x in ALLS) < 3690
S, O, X, N, T = starts('times_sum'), starts('times_own'), starts('times_softmax'), starts('times_layernorm'), starts('torch', False); C2 = starts('cub', False); SS = starts('times_small_softmax'); W = starts('times_waves')
P = starts('times_split'); assert abs(P['thread: whole'] / first - 1) < .01
X['formula, one thread per row'] = first      # one number for one kernel: the puzzle's program (the ladder's own run gave the same within 1 %)
UN = {'': 1, 'K': 1e3, 'M': 1e6, 'G': 1e9}
C = []
for l in (read('out/counts_split.txt') + '\n' + read('out/counts.txt')).split('\n'):
    p = l.split(' | '); d = {'name': p[1], 'blocks': int(p[2].split()[0]), 'size': int(p[2].split()[-1])}
    for q in p[3:]:
        m = re.match(r'(\S+) (?:(\w+) )?([\d.,]+)$', q); u = m[2] or ''; d[m[1]] = float(m[3].replace(',', '')) * (UN[u[0]] if re.match('[KMG]byte', u) else 1)
    C.append(d)
def count(name, metric, blocks=None): return next(d for d in C if d['name'] == name and blocks in (None, d['blocks']) and metric in d)[metric]
INST, LD, RED, DR, L2B, PC = 'smsp__inst_executed.sum', 'smsp__inst_executed_op_global_ld.sum', 'smsp__inst_executed_op_global_red.sum', 'dram__bytes_op_read.sum', 'l1tex__m_xbar2l1tex_read_bytes_mem_lg_op_ld.sum', 'l1tex__average_t_sectors_per_request_pipe_lsu_mem_global_op_ld.ratio'
L2W, LN_, ST = 'l1tex__m_l1tex2xbar_write_bytes_mem_lg_op_st.sum', 'l1tex__t_set_accesses_pipe_lsu_mem_global_op_ld.sum', 'smsp__inst_executed_op_global_st.sum'
tr = lambda cells, on=0: f'<tr{" class=on" if on else ""}>' + ''.join(cells) + '</tr>'; n = lambda v: f'<td class="n">{v}</td>'; t = lambda v: f'<td>{v}</td>'
f1 = lambda v: f'{v:.1f}'; f2 = lambda v: f'{v:.2f}'
def grab(f, start, end='\n}'): s = read(f); a = s.index(start); return s[a:s.index(end, a) + len(end)]
SM = 'softmax.cu'; FILES = {k: read(k) for k in ('softmax_first.cu', 'softmax.cu', 'sum.cu', 'layernorm.cu', 'library.cu')} | {'first kernel': grab('softmax_first.cu', '__global__'), 'warp_sum': grab(SM, '// the sum over'), 'warp_max': grab(SM, '// the same with'), 'softmax': grab(SM, '// rows of 64'), 'add_losses': grab('sum.cu', '__global__'), 'layernorm': grab('layernorm.cu', '// lane 5')}
LIM, LIMS = 4 * 2 * 2097152 * 64 / 1.70e12 * 1e6, 4 * 134217728 / 1.70e12 * 1e6; assert round(LIM) == 632 and round(LIMS) == 316
OUT = {'first': '$ nvcc -arch=sm_120 softmax_first.cu -o softmax_first\n$ ./softmax_first\n' + F, 'second': G, 'sum': SU, 'library': '$ ./library\n' + read('out/library.txt')}
BL = [524288, 131072, 32768, 2048, 512, 128]; assert all(count('add_losses', RED, b) == b for b in BL)
LN = [l.split() for l in read('out/layernorm.txt').split('\n')[1:]]; VAL = read('out/values.txt')
def small(v): v = float(v); return f'{v:.7f}'.rstrip('0') if v < .001 else f'{v:.4f}' if v < 1 else n0(v)
sp = {}
for l in VAL.split('\n'):
    m = re.match(r'row: (.+?) \| formula (.*?) \| ours (.*?) \| PyTorch (.*?) \| (\d+) wrong', l)
    if m: assert m[5] == '0', l; sp[m[1]] = [json.loads(m[k].replace('nan', '"nan"')) for k in (2, 3, 4)]
sh = lambda v: 'all nan' if all(x == 'nan' for x in v) else ', '.join('nan' if x == 'nan' else ('0' if x == 0 else f'{x:.4f}') for x in v)
soft = [l.split(' | ') for l in VAL.split('\n') if re.match(r'softmax, \d+ rows', l)]; assert len(soft) == 6 and all(p[1] == '0' for p in soft); assert "constant row: 0 wrong" in VAL
sworst = max(float(p[2]) for p in soft); tworst = float(re.search(r'PyTorch softmax in 32 bits \| 0 \| (\S+)', VAL)[1]); ln3 = re.findall(r'layernorm, mean 3000, \d+ rows, 20 launches \| ours (\S+) \| PyTorch (\S+)', VAL)
one = lambda v: f'{v:.7f}'.rstrip('0')
lad = [('formula, one thread per row', 'sm_formula', 'one thread for each row, the formula', 0), ('with the maximum, one thread per row', 'sm_thread', '1. and the largest score subtracted', 0), ('one warp per row, reads three times', 'sm_warp_again', '2. one warp for each row', 0), ("the page's kernel", 'softmax', '3. read once: <code>softmax.cu</code>', 1), ('reads once, blocks of 32', 'softmax', '4. the same, 32 threads in a thread block', 0)]
cb = {4: 2097152, 3: 262144}; cn = lambda i, m: count(lad[i][1], m, cb.get(i))
GB = lambda name, *m, b=None: round(sum(count(name, q, b) for q in m) / 1e9, 2)
assert GB('sm_formula', L2W) == 4.29 and GB('sm_formula', DR) < 1 and count('sm_formula', LN_) / count('sm_formula', LD) == 32 and count('wf_whole', LN_) / count('wf_whole', LD) == 1 and count('sm_formula', LN_) == 128 * 2097152 and 2 / 3 - .04 < GB('sm_formula', L2B) / 8.59 < 2 / 3 + .04
g_all, g_warp = GB('sm_formula', L2B, L2W), GB('wf_whole', L2B, L2W); g_us = g_all / 3.8e-3
assert T['card busy before, softmax, 2048 rows, PyTorch'] > 6 and 'softmax, 2048 rows, PyTorch | 4.13' in read('out/torch.txt')
V = {'w1030': n0(100 * (W['1030 blocks'] / W['1020 blocks'] - 1)), 'g_ours': f2(GB('softmax', L2B, L2W)), 'g_r': f2(GB('sm_formula', L2B)), 'g_w': f2(GB('sm_formula', L2W)), 'g_all': f2(g_all), 'g_warp': f2(g_warp), 'g_us': n0(g_us), 'tr': n0(P['thread: only reads']), 'tw': n0(P['thread: only writes']), 'wr': n0(P['warp: only reads']), 'ww': n0(P['warp: only writes']), 'o_us': n0(P['128 rows open per SM']), 'o_r': f2(count('few_open', L2B, 170) and next(d[L2B] for d in C if d['name'] == 'few_open' and d['size'] == 128) / 1e9), 'o_w': f2(count('few_open', L2W) / 1e9),
     'copy': n0(P['plain copy']), 'e32': n0(P['empty kernel, 2097152 of 32']), 'soff': n0(max(c for a, b, c in SPR)), 'so': f1(T['softmax, 2048 rows, ours']), 'st': f1(T['softmax, 2048 rows, PyTorch']), 'bn': f1(T['card busy before, softmax, 2048 rows, nothing']), 'bo': f1(T['card busy before, softmax, 2048 rows, ours']), 'bt': f1(T['card busy before, softmax, 2048 rows, PyTorch']), 'thrust': n0(C2[next(k for k in C2 if k.startswith('thrust'))]),
     'first': n0(first), 'ours': n0(ours), 'torch': n0(T['softmax, 2097152 rows, PyTorch']), 'lost': n0(first - round(T['softmax, 2097152 rows, PyTorch'])), 'empty': n0(O['empty kernel, 524288']), 'l4': n0(S['lesson 4']), 'adds': n0(O['only the atomic additions, 524288']), 'sshare': n0(100 * LIMS / S['131072 blocks']), 'sbest': n0(min(S[f'{b} blocks'] for b in BL)),
     'tsum': n0(T['sum, PyTorch']), 'osum': n0(T['sum, ours, 512 thread blocks']), 'gbx': n0(count('sm_thread', L2B) / count('softmax', L2B, 262144)), 'thr': n0(X[lad[1][0]]), 'wag': n0(X[lad[2][0]]), 'oshare': n0(100 * LIM / X[lad[3][0]]), 'cub': n0(C2[next(k for k in C2 if k.startswith('cub sum'))]),
     'smin': n0(min(ALLS)), 'smax': n0(max(ALLS)), 'w2040': n0(W['2040 blocks']), 'w2048': n0(W['2048 blocks']), 'small': f1(SS["the page's kernel"]), 'sworst': '0.0000' + one(sworst)[6:], 'tworst': '0.0000' + one(tworst)[6:], 'lno': f"{max(float(a) for a, b in ln3):.4f}", 'lnt': f"{max(float(b) for a, b in ln3):.4f}", 'lnfast': n0(N['one go']), 'lnours': n0(N['one warp per row'])}
g = lambda k: T[k]; gp = [('softmax, 2,097,152 rows of 64', 'softmax, 2097152 rows', LIM), ('LayerNorm, 524,288 rows of 256', 'layernorm, 524288 rows', LIM), ('softmax, the GPT\'s 2,048 rows of 64', 'softmax, 2048 rows', 2048 * 64 * 8 / 7.0e12 * 1e6), ('LayerNorm, the GPT\'s 512 rows of 256', 'layernorm, 512 rows', 512 * 256 * 8 / 7.0e12 * 1e6)]
ROWS = {'own': '\n'.join(tr([t(b), n(n0(count(c, INST) / 1e6)), n(n0(O[a]))], c == 'own_shuffle') for a, c, b in (('halving in shared memory', 'own_halving', 'halving in shared memory (lesson 4)'), ('one thread adds all 256', 'own_one', 'one thread adds all 256'), ('shuffles', 'own_shuffle', 'shuffles in each warp, then once more for the 8 warps'))),
    'sum': '\n'.join(tr([n(f'{b:,}'), n(n0(134217728 / b / 256)), n(f'{b:,}'), n(n0(S[f'{b} blocks']))], b == 512) for b in BL),
    'rows': '\n'.join(tr([t(w)] + [n(f(k, m)) for k in ('sm_formula', 'wf_whole')], w[:2] == 'GB') for w, m, f in (('lines in one read of a warp', LN_, lambda k, m: n0(count(k, m) / count(k, LD))), ('pieces in one read of a warp', PC, lambda k, m: n0(count(k, m))), ('GB read, L2 cache to SMs', L2B, lambda k, m: f2(count(k, m) / 1e9)), ('GB written, SMs to L2 cache', L2W, lambda k, m: f2(count(k, m) / 1e9))))
        + '\n' + tr([t('µs'), n(V['first']), n(n0(P['warp: whole']))]),
    'ln': '\n'.join(tr([n(f'{int(a):,}'), n(small(b)), n(small(c))], a == '3000') for a, b, c in LN),
    'special': '\n'.join(tr([t(b)] + [t(sh(v)) for v in sp[a]]) for a, b in (('ordinary', '1, 2, 3, 4'), ('a score of 100', '100, 2, 3, 4'), ('scores near -200', '−200, −201, −202, −203'), ('one -inf', '−inf, 2, 3, 4'), ('all -inf', '−inf, −inf, −inf, −inf'), ('one NaN', 'nan, 2, 3, 4'), ('one +inf', '+inf, 2, 3, 4'))),
    'ladder': '\n'.join(tr([t(c), n(f1(cn(i, LD) / 1e6)), n(f2((cn(i, L2B) + cn(i, L2W)) / 1e9)), n(n0(X[a])), n(n0(100 * LIM / X[a]) + ' %')], on) for i, (a, b, c, on) in enumerate(lad)),
    'torch': tr([t('the sum of 134,217,728 losses'), n(V['osum']), n(V['tsum']), n('316')]) + '\n' + '\n'.join(tr([t(a), n(n0(g(b + ', ours')) if l > 9 else f1(g(b + ', ours'))), n(n0(g(b + ', PyTorch')) if l > 9 else f1(g(b + ', PyTorch'))), n(n0(l) if l > 9 else f2(l))]) for a, b, l in gp)}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read().replace('@@TIME@@', READING)
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0), ('ROWS', ROWS, 0)): s = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: html.escape(d[m[1]], quote=False) if esc else d[m[1]], s)
        sys.stdout.write(s)
else:
    D = dict(first=first, torch=round(T['softmax, 2097152 rows, PyTorch']), blocks=[[b, S[f'{b} blocks']] for b in BL], split=[[w + ': ' + q, first if k == 'thread: whole' else P[k]] for a, w in (('thread', 'a thread for each row'), ('warp', 'a warp for each row')) for k, q in ((a + ': only reads', 'only the reads'), (a + ': only writes', 'only the writes'), (a + ': whole', 'the whole kernel'))], ln=[[float(x) for x in l] for l in LN], ladder=[[re.sub('<[^>]+>', '', c), X[a]] for a, b, c, on in lad])
    open(H + '/../parts/50_js_so_data.js', 'w').write('// written by src/lesson12/fill.py from the recorded runs; do not edit by hand\nwindow.SOD=' + json.dumps(D, separators=(',', ':'), ensure_ascii=False) + ';\n'); print(V); [print(k, re.sub('<[^>]+>', ' ', v)) for k, v in ROWS.items()]
