"""Cuts the listings out of the built page, builds and runs them as printed, and the variants that the text tells in words. Prints one line for each; run.sh listings keeps them in out/listings.txt.
usage: python3 check_listings.py <build folder> <wrapper of the card's lock>"""
import html, os, re, subprocess as sp, sys
H = os.path.dirname(os.path.realpath(__file__)); B, card = sys.argv[1:]; page = open(H + '/../../index.html').read(); bad = 0
pre = [html.unescape(x) for x in re.findall(r'<pre class="mm-code[^"]*">([\s\S]*?)</pre>', page)]
lib = next(p for p in pre if 'int main()' in p and 'wide[]' in p); dist = next(p for p in pre if 'int main()' in p and 'matmul_wide' in p); own = open(H + '/own.cu').read()
def rep(s, a, b): assert s.count(a) == 1, a; return s.replace(a, b)
def say(ok, *t):
    global bad; bad += not ok; print('ok   ' if ok else 'WRONG', *t, flush=True)
def go(name, src, want):
    f = f'{B}/listing'; open(f + '.cu', 'w').write(src); c = sp.run(['nvcc', '-arch=sm_120', f + '.cu', '-L' + B + '/links', '-lcublas', '-o', f], capture_output=True, text=True)
    r = None if c.returncode else sp.run([*card.split(), f], capture_output=True, text=True); o = c.stderr if r is None else r.stdout.strip() or f'exit {r.returncode}: {r.stderr.strip()[-150:]}'; say(re.search(want, o), name, '|', o.replace('\n', '; ')[:330])
RIGHT = r'ours +\d+ us, 1000 results checked, 0 wrong\ncuBLAS +\d+ us, 1000 results checked, 0 wrong'
go('library.cu', lib, r'^A first, wrong: 11 14  6  8 \| 20 26  6  8\nB first, right:  7  5  4 10 \| 16 11 13 25\na part, right:   7  5  4 10 \| 16 11 13 25$')
go('distance.cu', dist, RIGHT)
go('Your turn 1: rows in place of cols as the leading dimension of B, second call', rep(lib, 'BLAS(cublasSgemm(handle, N, N, cols, rows, inner, &one, cB, cols, cA,', 'BLAS(cublasSgemm(handle, N, N, cols, rows, inner, &one, cB, rows, cA,'), r'cublasSgemm.*: ')
go('Your turn 2: P = 4', rep(dist, 'const int P = 8;', 'const int P = 4;'), RIGHT)
for a in ('A first, wrong', 'B first, right'):
    l = re.search(rf'  (BLAS\([^\n]*)\n  show\("{a}', lib)[1]; say(sum(l in p for p in pre) == 2, 'the call shown alone is the one in library.cu |', a)
flat = lambda s: re.sub(r'\s+', ' ', re.sub(r'//[^\n]*', '', s)); f = next(p for p in pre if p.startswith('for (int i = me * 4;')); say(flat(f).strip() in flat(dist), 'the fetching loop shown alone is the one in distance.cu')
t = next(p for p in pre if 'erff' in p); say(all(x.strip() in flat(own) for x in flat(t).replace(' }', ';').split(';') if x.strip()), 'the tail shown alone is the one in own.cu'); s = next(p for p in pre if 'small_products' in p); say(s.strip() in own, 'the kernel for tiny products is the one in own.cu')
print('problems', bad); sys.exit(bool(bad))
