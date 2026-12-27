"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_wt_data.js. With files: prints them with @@OUT name@@ (real output),
@@V name@@ (one value) and @@FILE name@@ (a program of this folder, or a piece of it) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip()
S = {m[1]: m[2].rstrip() for m in re.finditer(r'(?:^|\n)== (.+)\n([\s\S]*?)(?=\n== |$)', read('out/small.txt').replace('== who\n', ''))}
G = {m[1]: m[2].rstrip() for m in re.finditer(r'(?:^|\n)== (.+)\n([\s\S]*?)(?=\n== |$)', read('out/big.txt'))}
src, big, last = read('bias.cu'), read('big.cu'), read('last.cu')
def kernel(text, name): return re.search(r'__global__ void ' + name + r'\([\s\S]*?\n}', text)[0]
RIGHT = '  if (row < rows && col < cols) y[i] = x[i] + bias[col];'
assert '> ' + RIGHT in read('out/variants.txt')
OUT = {
    'puzzle': '$ nvcc -arch=sm_120 bias.cu -o bias\n$ ./bias\n' + S['map'],
    'right': '$ nvcc -arch=sm_120 bias.cu -o bias     (with the new test)\n$ ./bias\n' + S['right'],
    'ten': S['ten'], 'three': '\n'.join(S['three'].split('\n')[1:3]), 'ones int': '\n'.join(G['int'].split('\n')[:2]),
}
FILES = {'bias.cu': src, 'kernel': '// WRONG on purpose\n' + kernel(src, 'add_bias'), 'one index': kernel(last, 'add_bias'), 'ones int': '// WRONG on purpose\n' + kernel(big, 'ones_int'), 'ones long': kernel(big, 'ones_long')}
count = lambda t: int(re.search(r'43 columns: (\d+) of 2752 wrong', t)[1])
wrong = count(S['map']); five = [count(S[f'bias, start {k}']) for k in range(1, 6)]; MAP = read('out/map.txt').split('\n')
assert len(MAP) == 64 and sum(l.count('1') for l in MAP) == wrong and all('1' not in l[5:] and len(l) == 43 for l in MAP) and '1' not in MAP[0]
assert all('64 columns: 0 of 4096' in v for k, v in S.items() if k.startswith('bias') or k in ('map', 'right', 'wide', 'swapped'))
T = read('out/times.txt'); mid = lambda what: sorted(int(x) for x in re.findall(re.escape(what) + r' \|.*? median of 21 (\d+) us', T))
Q = {'32': mid('one index | thread block 1 x 32'), '256': mid('one index | thread block 1 x 256'), '16': mid('rows and columns | thread block 16 x 16'), 'col': mid('rows and columns | thread block 256 x 1'),
     '64': mid('one index of 64 bits | thread block 1 x 256'), 'e32': mid('a kernel that does nothing | thread block 1 x 32'), 'e256': mid('a kernel that does nothing | thread block 1 x 256')}
first = [S[f'small table, start {k}'].split('\n') for k in range(1, 11)]; GOOD = 'one test: ' + ' '.join(str(i + 1000 * (i % 6 + 1)) for i in range(18)); lucky = sum(f[0] == GOOD for f in first)
assert 0 < lucky < 10 and all('100 launches: 0 with' in f[1] for f in first)        # section 6: "some of the ten starts"; if a new run says something else, change the sentence
assert all(len(v) == 3 for v in Q.values()) and 'NO' not in T
m = {k: v[1] for k, v in Q.items()}; rows = [l.split() for l in read('out/grid.txt').split('\n')[1:]]; assert all(r[9] == 'yes' and int(r[7]) == int(r[0]) * int(r[1]) for r in rows)
V = {'wrong': str(wrong), 'others': f'{min(five)} to {max(five)}', 'five': ', '.join(map(str, five)), 'grids': str(len(rows)), 't 32': f"{m['32']:,}", 't 256': f"{m['256']:,}", 't 16': f"{m['16']:,}", 't col': f"{m['col']:,}", 't 64': f"{m['64']:,}", 'e 32': f"{m['e32']:,}", 'e 256': f"{m['e256']:,}", 'sum': f"{1263 + m['e256']:,}", 't ratio': f"{m['32'] / m['256']:.1f}",
     't spread': f"{max(100 * (v[2] / v[0] - 1) for v in Q.values()):.1f}", 'date': '27 December 2026'}
assert 'y[43] is 43, should be 1043' in S['map'] and '1' in MAP[1][0]        # section 6 follows this place
assert all('untouched: 0 of 3000000000' in G[k] for k in ('long', 'second')) and '65535 thread blocks in .y: no error' in G['limits'] and '65536 thread blocks in .y: invalid argument' in G['limits']
assert read('out/tools.txt').endswith('2026-12-27')
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): t = re.sub('@@' + tag + r' ([^@]+)@@', lambda k: html.escape(d[k[1]], quote=False) if esc else d[k[1]], t)
        sys.stdout.write(t)
else:
    data = dict(map=[[i for i, c in enumerate(l) if c == '1'] for l in MAP], wrong=wrong, t=m)
    open(H + '/../parts/50_js_wt_data.js', 'w').write('// written by src/lesson2/fill.py from the recorded runs; do not edit by hand\nwindow.WTD=' + json.dumps(data, separators=(',', ':')) + ';\n')
