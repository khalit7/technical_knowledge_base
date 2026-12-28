"""Cuts the listings out of the built page, builds and runs them as printed, and the variants that the text tells in words. Prints one line for each; run.sh listings keeps them in out/listings.txt.
usage: python3 check_listings.py <build folder> <wrapper of the card's lock>"""
import html, os, re, subprocess as sp, sys
H = os.path.dirname(os.path.realpath(__file__)); B, card = sys.argv[1:]; page = open(H + '/../../index.html').read(); bad = 0
pre = [html.unescape(x) for x in re.findall(r'<pre class="sm-code[^"]*">([\s\S]*?)</pre>', page)]
full = {k: next(p for p in pre if 'int main()' in p and f'__global__ void {k}(' in p) for k in ('matmul', 'matmul_tiled', 'matmul_transposed', 'two_tiles')}
def rep(s, a, b): assert s.count(a) >= 1, a; return s.replace(a, b)
def go(name, src, want, times=1):
    global bad; f = f'{B}/listing'; open(f + '.cu', 'w').write(src); c = sp.run(['nvcc', '-arch=sm_120', f + '.cu', '-o', f], capture_output=True, text=True)
    outs = [c.stderr.strip()] if c.returncode else [sp.run([*card.split(), f], capture_output=True, text=True).stdout.strip() for _ in range(times)]
    ok = all(re.search(want, o) for o in outs); bad += not ok; print('ok   ' if ok else 'WRONG', name, '|', ' / '.join(o.replace('\n', '; ')[:150] for o in outs), flush=True)
OK = r'results, 0 wrong$'; NO = r'results, [1-9]\d* wrong$'
go('matmul_plain.cu', full['matmul'], OK); go('matmul_tiled.cu', full['matmul_tiled'], OK); go('matmul_transposed.cu', full['matmul_transposed'], OK); go('dynamic.cu', full['two_tiles'], r'without permission: invalid argument\nwith permission: no error\ny\[5\] = 18, right: 18$')
t = full['matmul_tiled']; k = '    __syncthreads();\n'; i = t.index(k); j = t.index(k, i + 1)
go('Your turn 2: without the second barrier', t[:j] + t[j + len(k):], NO, 3); go('section 5: without the first barrier', t[:i] + t[i + len(k):], NO, 3)
p = full['matmul']; g = re.search(r'dim3 grid\([^;]*;', p)[0]; go('Your turn 3: 1 row x 256 columns', rep(p, g, 'dim3 grid((cols + 255) / 256, rows), block(256, 1);'), OK)
go('section 8: W = 33', rep(full['matmul_transposed'], 'W = 32;', 'W = 33;'), OK)
c = rep(rep(full['matmul_transposed'], 'b[r][c] = ', 'b[c][r] = '), 'b[c][k]', 'b[k][c]'); go('section 8, aside: transposed when stored', c, OK)
x = [q for q in pre if q.startswith('b[r][c ^ r] = ')][0].split('\n'); m = full['matmul_transposed']; m = re.sub(r'    b\[r\]\[c\] = [^\n]*', lambda _: '    ' + x[0], m); m = re.sub(r'sum \+= a\[r\]\[k\] \* b\[c\]\[k\];', lambda _: x[1], m); assert x[0] in m and x[1] in m; go('A3: shuffled columns', m, OK)
a1 = next(q for q in pre if '__global__ void tiled_any(' in q); n = t[:t.index('// a thread block makes')] + a1 + '\n\n' + t[t.index('int main()'):]; n = rep(rep(rep(n, 'cols = 1024', 'cols = 43'), 'grid(cols / 16, rows / 16)', 'grid((cols + 15) / 16, (rows + 15) / 16)'), 'matmul_tiled<<<', 'tiled_any<<<'); go('A1: any size, 43 columns', n, OK)
go('section 3: two tiles of 80 x 80', '__global__ void too_much(float* y) { __shared__ float a[80][80], b[80][80]; a[threadIdx.y][threadIdx.x] = 1; b[threadIdx.y][threadIdx.x] = 2; __syncthreads(); y[0] = a[0][0] + b[0][0]; }\nint main() {}\n', r'uses too much shared data \(0xc800 bytes, 0xc000 max\)')
for name, whole in (('matmul_plain.cu', 'matmul'), ('matmul_tiled.cu', 'matmul_tiled'), ('matmul_transposed.cu', 'matmul_transposed')):
    short = next(q for q in pre if 'int main()' not in q and f'__global__ void {whole}(' in q); body = short[short.index('__global__'):]; ok = body in full[whole]; bad += not ok; print('ok   ' if ok else 'WRONG', 'the kernel shown alone is the one in', name)
go('section 3: 64 x 64 threads', rep(full['matmul'], g, 'dim3 grid((cols + 63) / 64, (rows + 63) / 64), block(64, 64);'), r'^cudaGetLastError\(\): invalid argument$')
print('problems', bad); sys.exit(bool(bad))
